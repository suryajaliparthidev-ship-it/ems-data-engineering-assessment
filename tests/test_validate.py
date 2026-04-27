from src.etl.validate import validate_row


def test_validate_row_flags_negative_mileage() -> None:
    row = {
        "record_id": "1008",
        "submission_timestamp": "2026-04-01T09:25:00",
        "incident_number": "INC-9008",
        "agency_code": "AG04",
        "dispatch_timestamp": "2026-04-01T09:20:00",
        "scene_arrival_timestamp": "2026-04-01T09:35:00",
        "transport_timestamp": "2026-04-01T10:02:00",
        "incident_city": "Irving",
        "incident_state": "TX",
        "response_priority": "Low",
        "disposition_code": "NO_TREATMENT",
        "patient_gender": "F",
        "mileage": "-1",
        "patient_age": "35",
    }

    issues = validate_row(row)

    assert any(issue.error_type == "numeric_range" for issue in issues)


def test_validate_row_flags_bad_age() -> None:
    row = {
        "record_id": "1010",
        "submission_timestamp": "2026-04-01T10:02:00",
        "incident_number": "INC-9010",
        "agency_code": "AG05",
        "dispatch_timestamp": "2026-04-01T09:55:00",
        "scene_arrival_timestamp": "2026-04-01T10:10:00",
        "transport_timestamp": "2026-04-01T10:37:00",
        "incident_city": "Arlington",
        "incident_state": "TX",
        "response_priority": "Medium",
        "disposition_code": "TREATED_TRANSPORTED",
        "patient_gender": "M",
        "mileage": "10.1",
        "patient_age": "not_available",
    }

    issues = validate_row(row)

    assert any(issue.error_type == "numeric_format" for issue in issues)
