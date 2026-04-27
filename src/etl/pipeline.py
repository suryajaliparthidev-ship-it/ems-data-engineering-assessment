from __future__ import annotations

from pathlib import Path

from .audit import AuditLogger, configure_file_logger
from .config import load_field_mapping, load_settings
from .database import bootstrap_database, get_connection
from .extract import read_batches
from .load import insert_rejects, load_warehouse_batch, stage_batch
from .transform import transform_row
from .validate import validate_row


def run_pipeline(config_path: str | None = None) -> dict[str, int]:
    settings = load_settings(config_path)
    logger = configure_file_logger(settings.log_path)
    field_mapping = load_field_mapping(settings.field_mapping_path)

    connection = get_connection(settings.database_path)
    bootstrap_database(connection, settings.schema_sql_path)
    audit = AuditLogger(connection, logger)

    source_file_name = Path(settings.source_csv_path).name
    load_run_id = audit.start_run(settings.environment, settings.load_mode, source_file_name)

    metrics = {
        "extracted": 0,
        "staged": 0,
        "accepted": 0,
        "rejected": 0,
        "inserted_facts": 0,
        "updated_dimensions": 0,
    }

    try:
        for batch_number, batch in enumerate(
            read_batches(settings.source_csv_path, settings.batch_size, field_mapping),
            start=1,
        ):
            batch_label = f"batch_{batch_number}"
            metrics["extracted"] += len(batch)

            stage_step = audit.start_step(load_run_id, f"stage_{batch_label}")
            staged_count = stage_batch(connection, load_run_id, source_file_name, batch)
            metrics["staged"] += staged_count
            audit.finish_step(stage_step, load_run_id, f"stage_{batch_label}", "SUCCESS", staged_count, "raw rows staged")

            validation_step = audit.start_step(load_run_id, f"validate_{batch_label}")
            accepted_rows: list[dict[str, object]] = []
            rejected_rows: list[dict[str, object]] = []

            for row in batch:
                issues = validate_row(row)
                if issues:
                    for issue in issues:
                        rejected_rows.append(
                            {
                                "source_row_number": row["source_row_number"],
                                "record_id": row.get("record_id"),
                                "error_type": issue.error_type,
                                "error_message": issue.message,
                                "raw_payload": row,
                            }
                        )
                    continue

                accepted_rows.append(transform_row(row))

            rejected_record_count = len({item["source_row_number"] for item in rejected_rows})
            reject_count = insert_rejects(connection, load_run_id, rejected_rows[: settings.reject_limit])
            metrics["accepted"] += len(accepted_rows)
            metrics["rejected"] += rejected_record_count
            audit.finish_step(
                validation_step,
                load_run_id,
                f"validate_{batch_label}",
                "SUCCESS",
                len(batch),
                f"accepted={len(accepted_rows)} rejected_rows={rejected_record_count} reject_entries={reject_count}",
            )

            load_step = audit.start_step(load_run_id, f"load_{batch_label}")
            load_metrics = load_warehouse_batch(
                connection,
                load_run_id,
                source_file_name,
                accepted_rows,
                settings.load_mode,
            )
            metrics["inserted_facts"] += load_metrics["inserted_facts"]
            metrics["updated_dimensions"] += load_metrics["updated_dimensions"]
            audit.finish_step(
                load_step,
                load_run_id,
                f"load_{batch_label}",
                "SUCCESS",
                len(accepted_rows),
                f"facts_inserted={load_metrics['inserted_facts']} dim_updates={load_metrics['updated_dimensions']}",
            )

        audit.finish_run(load_run_id, "SUCCESS", metrics)
        return metrics
    except Exception as exc:
        audit.finish_run(load_run_id, "FAILED", metrics, str(exc))
        raise
    finally:
        connection.close()
