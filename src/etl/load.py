from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def stage_batch(
    connection: sqlite3.Connection,
    load_run_id: int,
    source_file_name: str,
    rows: list[dict[str, str]],
) -> int:
    payload = []
    for row in rows:
        payload.append(
            (
                load_run_id,
                source_file_name,
                int(row["source_row_number"]),
                row.get("record_id"),
                row.get("submission_timestamp"),
                row.get("incident_number"),
                row.get("patient_id"),
                row.get("agency_code"),
                row.get("agency_name"),
                row.get("unit_id"),
                row.get("unit_type"),
                row.get("dispatch_timestamp"),
                row.get("scene_arrival_timestamp"),
                row.get("transport_timestamp"),
                row.get("incident_city"),
                row.get("incident_state"),
                row.get("zip_code"),
                row.get("response_priority"),
                row.get("complaint_code"),
                row.get("disposition_code"),
                row.get("mileage"),
                row.get("patient_age"),
                row.get("patient_gender"),
                row.get("payer_type"),
                json.dumps(row, sort_keys=True),
            )
        )

    connection.executemany(
        """
        INSERT INTO stg_ems_raw (
            load_run_id,
            source_file_name,
            source_row_number,
            record_id,
            submission_timestamp,
            incident_number,
            patient_id,
            agency_code,
            agency_name,
            unit_id,
            unit_type,
            dispatch_timestamp,
            scene_arrival_timestamp,
            transport_timestamp,
            incident_city,
            incident_state,
            zip_code,
            response_priority,
            complaint_code,
            disposition_code,
            mileage,
            patient_age,
            patient_gender,
            payer_type,
            raw_payload
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        payload,
    )
    connection.commit()
    return len(payload)


def insert_rejects(
    connection: sqlite3.Connection,
    load_run_id: int,
    rejected_rows: list[dict[str, object]],
) -> int:
    if not rejected_rows:
        return 0

    payload = [
        (
            load_run_id,
            int(item["source_row_number"]),
            item.get("record_id"),
            item["error_type"],
            item["error_message"],
            json.dumps(item["raw_payload"], sort_keys=True),
        )
        for item in rejected_rows
    ]

    connection.executemany(
        """
        INSERT INTO audit_etl_reject (
            load_run_id,
            source_row_number,
            record_id,
            error_type,
            error_message,
            raw_payload
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        payload,
    )
    connection.commit()
    return len(payload)


def _ensure_date(connection: sqlite3.Connection, attributes: dict[str, object]) -> None:
    connection.execute(
        """
        INSERT OR IGNORE INTO dw_dim_date (
            date_key,
            full_date,
            day_number,
            month_number,
            month_name,
            quarter_number,
            year_number,
            is_weekend
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            attributes["date_key"],
            attributes["full_date"],
            attributes["day_number"],
            attributes["month_number"],
            attributes["month_name"],
            attributes["quarter_number"],
            attributes["year_number"],
            attributes["is_weekend"],
        ),
    )


def _ensure_time(connection: sqlite3.Connection, attributes: dict[str, object]) -> None:
    connection.execute(
        """
        INSERT OR IGNORE INTO dw_dim_time (
            time_key,
            full_time,
            hour_number,
            minute_number
        ) VALUES (?, ?, ?, ?)
        """,
        (
            attributes["time_key"],
            attributes["full_time"],
            attributes["hour_number"],
            attributes["minute_number"],
        ),
    )


def _upsert_scd2_dimension(
    connection: sqlite3.Connection,
    table_name: str,
    natural_key_fields: tuple[str, ...],
    attributes: dict[str, object],
) -> tuple[int, int]:
    key_name = "patient_key" if table_name == "dw_dim_patient" else "agency_key"
    where_clause = " AND ".join(f"{field} = ?" for field in natural_key_fields)
    natural_key_values = tuple(attributes[field] for field in natural_key_fields)

    current_row = connection.execute(
        f"""
        SELECT *
        FROM {table_name}
        WHERE {where_clause}
          AND is_current = 1
        """,
        natural_key_values,
    ).fetchone()

    if current_row and current_row["source_hash"] == attributes["source_hash"]:
        return int(current_row[key_name]), 0

    if current_row:
        connection.execute(
            f"""
            UPDATE {table_name}
            SET effective_end_at = ?,
                is_current = 0
            WHERE {key_name} = ?
            """,
            (_utc_now(), current_row[key_name]),
        )

    insert_sql = f"""
        INSERT INTO {table_name} (
            {", ".join(attributes.keys())},
            effective_start_at,
            effective_end_at,
            is_current
        ) VALUES (
            {", ".join("?" for _ in attributes)},
            ?, ?, ?
        )
    """
    cursor = connection.execute(
        insert_sql,
        tuple(attributes.values()) + (_utc_now(), "9999-12-31", 1),
    )
    return int(cursor.lastrowid), 1


def _upsert_type1_dimension(
    connection: sqlite3.Connection,
    table_name: str,
    key_name: str,
    attributes: dict[str, object],
) -> tuple[int, int]:
    row = connection.execute(
        f"SELECT {key_name} FROM {table_name} WHERE source_hash = ?",
        (attributes["source_hash"],),
    ).fetchone()
    if row:
        return int(row[key_name]), 0

    cursor = connection.execute(
        f"""
        INSERT INTO {table_name} ({", ".join(attributes.keys())})
        VALUES ({", ".join("?" for _ in attributes)})
        """,
        tuple(attributes.values()),
    )
    return int(cursor.lastrowid), 1


def _fact_exists(connection: sqlite3.Connection, record_id: str) -> bool:
    row = connection.execute(
        "SELECT 1 FROM dw_fact_ems_event WHERE record_id = ?",
        (record_id,),
    ).fetchone()
    return bool(row)


def load_warehouse_batch(
    connection: sqlite3.Connection,
    load_run_id: int,
    source_file_name: str,
    accepted_rows: list[dict[str, object]],
    load_mode: str,
) -> dict[str, int]:
    inserted_facts = 0
    updated_dimensions = 0

    for row in accepted_rows:
        _ensure_date(connection, row["date_attributes"])
        _ensure_time(connection, row["dispatch_time_attributes"])
        _ensure_time(connection, row["scene_time_attributes"])
        _ensure_time(connection, row["transport_time_attributes"])

        patient_key, patient_updates = _upsert_scd2_dimension(
            connection,
            "dw_dim_patient",
            ("patient_id",),
            row["patient_attributes"],
        )
        agency_key, agency_updates = _upsert_scd2_dimension(
            connection,
            "dw_dim_agency",
            ("agency_code", "unit_id"),
            row["agency_attributes"],
        )
        location_key, location_updates = _upsert_type1_dimension(
            connection,
            "dw_dim_location",
            "location_key",
            row["location_attributes"],
        )
        disposition_key, disposition_updates = _upsert_type1_dimension(
            connection,
            "dw_dim_disposition",
            "disposition_key",
            row["disposition_attributes"],
        )

        updated_dimensions += patient_updates + agency_updates + location_updates + disposition_updates

        fact_exists = _fact_exists(connection, row["record_id"])
        if load_mode == "incremental" and fact_exists:
            continue

        connection.execute(
            """
            INSERT INTO dw_fact_ems_event (
                record_id,
                incident_number,
                submission_timestamp,
                submission_date_key,
                dispatch_time_key,
                scene_arrival_time_key,
                transport_time_key,
                patient_key,
                agency_key,
                location_key,
                disposition_key,
                load_run_id,
                source_file_name,
                source_row_number,
                mileage,
                response_minutes,
                scene_minutes,
                transport_minutes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(record_id) DO UPDATE SET
                incident_number = excluded.incident_number,
                submission_timestamp = excluded.submission_timestamp,
                submission_date_key = excluded.submission_date_key,
                dispatch_time_key = excluded.dispatch_time_key,
                scene_arrival_time_key = excluded.scene_arrival_time_key,
                transport_time_key = excluded.transport_time_key,
                patient_key = excluded.patient_key,
                agency_key = excluded.agency_key,
                location_key = excluded.location_key,
                disposition_key = excluded.disposition_key,
                load_run_id = excluded.load_run_id,
                source_file_name = excluded.source_file_name,
                source_row_number = excluded.source_row_number,
                mileage = excluded.mileage,
                response_minutes = excluded.response_minutes,
                scene_minutes = excluded.scene_minutes,
                transport_minutes = excluded.transport_minutes
            """,
            (
                row["record_id"],
                row["incident_number"],
                row["submission_timestamp"],
                row["submission_date_key"],
                row["dispatch_time_key"],
                row["scene_arrival_time_key"],
                row["transport_time_key"],
                patient_key,
                agency_key,
                location_key,
                disposition_key,
                load_run_id,
                source_file_name,
                row["source_row_number"],
                row["mileage"],
                row["response_minutes"],
                row["scene_minutes"],
                row["transport_minutes"],
            ),
        )

        if not fact_exists:
            inserted_facts += 1

    connection.commit()
    return {
        "inserted_facts": inserted_facts,
        "updated_dimensions": updated_dimensions,
    }
