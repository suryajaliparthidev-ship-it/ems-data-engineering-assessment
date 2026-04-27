from src.etl.transform import transform_row


def test_transform_row_derives_keys_and_metrics() -> None:
    row = {
        "record_id": "1001",
        "submission_timestamp": "2026-04-01T07:10:00",
        "incident_number": "INC-9001",
        "patient_id": "PAT-501",
        "agency_code": "AG01",
        "agency_name": "Metro EMS",
        "unit_id": "U-10",
        "unit_type": "ALS",
        "dispatch_timestamp": "2026-04-01T07:02:00",
        "scene_arrival_timestamp": "2026-04-01T07:14:00",
        "transport_timestamp": "2026-04-01T07:35:00",
        "incident_city": "Dallas",
        "incident_state": "TX",
        "zip_code": "75001",
        "response_priority": "High",
        "complaint_code": "CHEST_PAIN",
        "disposition_code": "TREATED_TRANSPORTED",
        "mileage": "12.4",
        "patient_age": "67",
        "patient_gender": "F",
        "payer_type": "Medicare",
        "source_row_number": "2",
    }

    transformed = transform_row(row)

    assert transformed["submission_date_key"] == 20260401
    assert transformed["dispatch_time_key"] == 702
    assert transformed["response_minutes"] == 12
    assert transformed["scene_minutes"] == 21
    assert transformed["transport_minutes"] == 33
    assert transformed["patient_attributes"]["patient_id"] == "PAT-501"
