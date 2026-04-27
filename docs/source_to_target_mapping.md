# Source To Target Mapping

This file documents the default mapping used by the local demo dataset. The same structure can be reused for the real assessment CSV by updating `config/field_mapping.json`.

## Source File

- `data/sample_ems_records.csv`

## Row Grain

- One source row represents one EMS event submission.

## Mapping Summary

| Source Column | Target Layer | Target Column / Usage |
| --- | --- | --- |
| `record_id` | staging / fact | Business identifier for `fact_ems_event.record_id` |
| `submission_timestamp` | staging / date dimension / fact | Derives `submission_date_key` and fact timestamp |
| `incident_number` | staging / fact | Operational incident reference |
| `patient_id` | staging / patient dimension | Natural key for `dim_patient` |
| `agency_code` | staging / agency dimension | Natural key for `dim_agency` |
| `agency_name` | staging / agency dimension | Agency descriptive attribute |
| `unit_id` | staging / agency dimension | Unit-level natural key component |
| `unit_type` | staging / agency dimension | Unit descriptive attribute |
| `dispatch_timestamp` | staging / time dimension / fact | Derives dispatch time key and response metrics |
| `scene_arrival_timestamp` | staging / time dimension / fact | Derives scene time key and duration metrics |
| `transport_timestamp` | staging / time dimension / fact | Derives transport time key and duration metrics |
| `incident_city` | staging / location dimension | Location rollup attribute |
| `incident_state` | staging / location dimension | Location rollup attribute |
| `zip_code` | staging / location dimension | Location rollup attribute |
| `response_priority` | staging / disposition dimension | Normalized operational priority |
| `complaint_code` | staging / disposition dimension | Complaint grouping attribute |
| `disposition_code` | staging / disposition dimension | Final event status / outcome |
| `mileage` | staging / fact | Numeric measure |
| `patient_age` | staging / patient dimension | Patient attribute |
| `patient_gender` | staging / patient dimension | Patient attribute |
| `payer_type` | staging / patient dimension | Patient attribute |

## Derived Columns

- `submission_date_key`: `YYYYMMDD` integer from `submission_timestamp`
- `dispatch_time_key`: `HHMM` integer from `dispatch_timestamp`
- `scene_arrival_time_key`: `HHMM` integer from `scene_arrival_timestamp`
- `transport_time_key`: `HHMM` integer from `transport_timestamp`
- `response_minutes`: minutes between dispatch and scene arrival
- `scene_minutes`: minutes between scene arrival and transport
- `transport_minutes`: minutes between dispatch and transport
- `source_hash`: deterministic hash for dimension change detection

## Reject Strategy

Rows are rejected when they fail validation for:

- required fields
- timestamp parsing
- timestamp sequence
- domain value validation
- negative or non-numeric mileage
- invalid patient age

Each reject entry preserves the raw row payload for traceability.
