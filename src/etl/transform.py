from __future__ import annotations

import hashlib
from datetime import datetime


def _clean_text(value: str, fallback: str = "Unknown") -> str:
    cleaned = (value or "").strip()
    return cleaned if cleaned else fallback


def _hash_parts(*parts: str) -> str:
    joined = "|".join(parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def _parse_timestamp(raw_value: str) -> datetime:
    return datetime.fromisoformat(raw_value)


def _time_key(timestamp_value: datetime) -> int:
    return timestamp_value.hour * 100 + timestamp_value.minute


def _date_key(timestamp_value: datetime) -> int:
    return int(timestamp_value.strftime("%Y%m%d"))


def _minutes_between(start_time: datetime, end_time: datetime) -> int:
    return int((end_time - start_time).total_seconds() // 60)


def transform_row(row: dict[str, str]) -> dict[str, object]:
    submission_ts = _parse_timestamp(row["submission_timestamp"])
    dispatch_ts = _parse_timestamp(row["dispatch_timestamp"])
    scene_ts = _parse_timestamp(row["scene_arrival_timestamp"])
    transport_ts = _parse_timestamp(row["transport_timestamp"])

    patient_id = _clean_text(row.get("patient_id", ""), fallback="UNKNOWN")
    patient_age = int(row["patient_age"]) if row.get("patient_age") else None
    patient_gender = _clean_text(row.get("patient_gender", "").upper(), fallback="Unknown")
    payer_type = _clean_text(row.get("payer_type", "Unknown"))

    agency_code = _clean_text(row.get("agency_code", ""), fallback="UNKNOWN")
    agency_name = _clean_text(row.get("agency_name", "Unknown Agency"))
    unit_id = _clean_text(row.get("unit_id", ""), fallback="UNKNOWN")
    unit_type = _clean_text(row.get("unit_type", "Unknown"))

    incident_city = _clean_text(row.get("incident_city", "Unknown"))
    incident_state = _clean_text(row.get("incident_state", "Unknown"))
    zip_code = _clean_text(row.get("zip_code", "Unknown"))

    response_priority = _clean_text(row.get("response_priority", "").upper(), fallback="UNKNOWN")
    complaint_code = _clean_text(row.get("complaint_code", "").upper(), fallback="UNKNOWN")
    disposition_code = _clean_text(row.get("disposition_code", "").upper(), fallback="UNKNOWN")

    patient_hash = _hash_parts(patient_id, str(patient_age), patient_gender, payer_type)
    agency_hash = _hash_parts(agency_code, agency_name, unit_id, unit_type)
    location_hash = _hash_parts(incident_city, incident_state, zip_code)
    disposition_hash = _hash_parts(complaint_code, disposition_code, response_priority)

    return {
        "record_id": row["record_id"],
        "incident_number": row["incident_number"],
        "submission_timestamp": submission_ts.isoformat(),
        "submission_date_key": _date_key(submission_ts),
        "dispatch_time_key": _time_key(dispatch_ts),
        "scene_arrival_time_key": _time_key(scene_ts),
        "transport_time_key": _time_key(transport_ts),
        "source_row_number": int(row["source_row_number"]),
        "mileage": float(row["mileage"]) if row.get("mileage") else None,
        "response_minutes": _minutes_between(dispatch_ts, scene_ts),
        "scene_minutes": _minutes_between(scene_ts, transport_ts),
        "transport_minutes": _minutes_between(dispatch_ts, transport_ts),
        "date_attributes": {
            "date_key": _date_key(submission_ts),
            "full_date": submission_ts.date().isoformat(),
            "day_number": submission_ts.day,
            "month_number": submission_ts.month,
            "month_name": submission_ts.strftime("%B"),
            "quarter_number": ((submission_ts.month - 1) // 3) + 1,
            "year_number": submission_ts.year,
            "is_weekend": int(submission_ts.weekday() >= 5),
        },
        "dispatch_time_attributes": {
            "time_key": _time_key(dispatch_ts),
            "full_time": dispatch_ts.time().replace(second=0, microsecond=0).isoformat(),
            "hour_number": dispatch_ts.hour,
            "minute_number": dispatch_ts.minute,
        },
        "scene_time_attributes": {
            "time_key": _time_key(scene_ts),
            "full_time": scene_ts.time().replace(second=0, microsecond=0).isoformat(),
            "hour_number": scene_ts.hour,
            "minute_number": scene_ts.minute,
        },
        "transport_time_attributes": {
            "time_key": _time_key(transport_ts),
            "full_time": transport_ts.time().replace(second=0, microsecond=0).isoformat(),
            "hour_number": transport_ts.hour,
            "minute_number": transport_ts.minute,
        },
        "patient_attributes": {
            "patient_id": patient_id,
            "patient_age": patient_age,
            "patient_gender": patient_gender,
            "payer_type": payer_type,
            "source_hash": patient_hash,
        },
        "agency_attributes": {
            "agency_code": agency_code,
            "agency_name": agency_name,
            "unit_id": unit_id,
            "unit_type": unit_type,
            "source_hash": agency_hash,
        },
        "location_attributes": {
            "incident_city": incident_city,
            "incident_state": incident_state,
            "zip_code": zip_code,
            "source_hash": location_hash,
        },
        "disposition_attributes": {
            "complaint_code": complaint_code,
            "disposition_code": disposition_code,
            "response_priority": response_priority,
            "source_hash": disposition_hash,
        },
    }
