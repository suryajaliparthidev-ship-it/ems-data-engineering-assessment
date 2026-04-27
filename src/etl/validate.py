from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


ALLOWED_PRIORITIES = {"HIGH", "MEDIUM", "LOW", "URGENT"}
ALLOWED_DISPOSITIONS = {
    "TREATED_TRANSPORTED",
    "TREATED_RELEASED",
    "NO_TREATMENT",
    "TRANSFERRED",
    "CANCELLED",
}
ALLOWED_GENDERS = {"F", "M", "X", "U", ""}
REQUIRED_FIELDS = (
    "record_id",
    "submission_timestamp",
    "incident_number",
    "agency_code",
    "dispatch_timestamp",
    "scene_arrival_timestamp",
    "transport_timestamp",
    "incident_city",
    "incident_state",
)


@dataclass
class ValidationIssue:
    error_type: str
    message: str


def _parse_timestamp(raw_value: str, field_name: str) -> tuple[datetime | None, ValidationIssue | None]:
    try:
        return datetime.fromisoformat(raw_value), None
    except ValueError:
        return None, ValidationIssue("timestamp_format", f"{field_name} is not a valid ISO timestamp")


def validate_row(row: dict[str, str]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    for field_name in REQUIRED_FIELDS:
        if not row.get(field_name):
            issues.append(ValidationIssue("required_field", f"{field_name} is required"))

    dispatch_time = scene_time = transport_time = None
    for field_name in ("submission_timestamp", "dispatch_timestamp", "scene_arrival_timestamp", "transport_timestamp"):
        raw_value = row.get(field_name, "")
        if raw_value:
            parsed_value, error = _parse_timestamp(raw_value, field_name)
            if error:
                issues.append(error)
            else:
                if field_name == "dispatch_timestamp":
                    dispatch_time = parsed_value
                elif field_name == "scene_arrival_timestamp":
                    scene_time = parsed_value
                elif field_name == "transport_timestamp":
                    transport_time = parsed_value

    if dispatch_time and scene_time and dispatch_time > scene_time:
        issues.append(ValidationIssue("time_sequence", "dispatch_timestamp occurs after scene_arrival_timestamp"))

    if scene_time and transport_time and scene_time > transport_time:
        issues.append(ValidationIssue("time_sequence", "scene_arrival_timestamp occurs after transport_timestamp"))

    response_priority = row.get("response_priority", "").upper()
    if response_priority and response_priority not in ALLOWED_PRIORITIES:
        issues.append(ValidationIssue("domain_validation", "response_priority is outside the supported value set"))

    disposition_code = row.get("disposition_code", "").upper()
    if disposition_code and disposition_code not in ALLOWED_DISPOSITIONS:
        issues.append(ValidationIssue("domain_validation", "disposition_code is outside the supported value set"))

    patient_gender = row.get("patient_gender", "").upper()
    if patient_gender not in ALLOWED_GENDERS:
        issues.append(ValidationIssue("domain_validation", "patient_gender is outside the supported value set"))

    mileage = row.get("mileage", "")
    if mileage:
        try:
            if float(mileage) < 0:
                issues.append(ValidationIssue("numeric_range", "mileage cannot be negative"))
        except ValueError:
            issues.append(ValidationIssue("numeric_format", "mileage must be numeric"))

    patient_age = row.get("patient_age", "")
    if patient_age:
        try:
            numeric_age = int(patient_age)
            if numeric_age < 0 or numeric_age > 120:
                issues.append(ValidationIssue("numeric_range", "patient_age must be between 0 and 120"))
        except ValueError:
            issues.append(ValidationIssue("numeric_format", "patient_age must be a whole number"))

    return issues
