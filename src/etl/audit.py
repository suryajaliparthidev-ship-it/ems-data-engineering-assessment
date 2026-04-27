from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def configure_file_logger(log_path: Path) -> logging.Logger:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("ems_assessment")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(log_path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)

    return logger


class AuditLogger:
    def __init__(self, connection: sqlite3.Connection, logger: logging.Logger) -> None:
        self.connection = connection
        self.logger = logger

    def start_run(self, environment: str, load_mode: str, source_file_name: str) -> int:
        cursor = self.connection.execute(
            """
            INSERT INTO audit_etl_run (
                run_started_at,
                environment_name,
                load_mode,
                source_file_name,
                status
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (utc_now(), environment, load_mode, source_file_name, "RUNNING"),
        )
        self.connection.commit()
        load_run_id = int(cursor.lastrowid)
        self.logger.info("run=%s started source=%s mode=%s", load_run_id, source_file_name, load_mode)
        return load_run_id

    def finish_run(self, load_run_id: int, status: str, metrics: dict[str, int], error_message: str | None = None) -> None:
        self.connection.execute(
            """
            UPDATE audit_etl_run
            SET run_finished_at = ?,
                status = ?,
                extracted_row_count = ?,
                staged_row_count = ?,
                accepted_row_count = ?,
                rejected_row_count = ?,
                inserted_fact_count = ?,
                updated_dimension_count = ?,
                error_message = ?
            WHERE load_run_id = ?
            """,
            (
                utc_now(),
                status,
                metrics.get("extracted", 0),
                metrics.get("staged", 0),
                metrics.get("accepted", 0),
                metrics.get("rejected", 0),
                metrics.get("inserted_facts", 0),
                metrics.get("updated_dimensions", 0),
                error_message,
                load_run_id,
            ),
        )
        self.connection.commit()
        self.logger.info("run=%s finished status=%s metrics=%s", load_run_id, status, metrics)

    def start_step(self, load_run_id: int, step_name: str) -> int:
        cursor = self.connection.execute(
            """
            INSERT INTO audit_etl_step_log (
                load_run_id,
                step_name,
                step_started_at,
                status
            ) VALUES (?, ?, ?, ?)
            """,
            (load_run_id, step_name, utc_now(), "RUNNING"),
        )
        self.connection.commit()
        self.logger.info("run=%s step=%s started", load_run_id, step_name)
        return int(cursor.lastrowid)

    def finish_step(
        self,
        step_log_id: int,
        load_run_id: int,
        step_name: str,
        status: str,
        row_count: int | None = None,
        message: str | None = None,
    ) -> None:
        self.connection.execute(
            """
            UPDATE audit_etl_step_log
            SET step_finished_at = ?,
                status = ?,
                row_count = ?,
                message = ?
            WHERE step_log_id = ?
            """,
            (utc_now(), status, row_count, message, step_log_id),
        )
        self.connection.commit()
        self.logger.info(
            "run=%s step=%s finished status=%s row_count=%s message=%s",
            load_run_id,
            step_name,
            status,
            row_count,
            message,
        )
