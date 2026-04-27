# EMS Data Engineering Assessment

This repository contains an end-to-end, production-minded EMS ETL solution built for the technical assessment brief. The project stages raw CSV data, validates and transforms the records, and loads them into a Kimball-style dimensional warehouse.

The default local run path uses Python and SQLite so the project can be executed quickly on a laptop. The dimensional model and DDL scripts are also provided in SQL Server style because that is the preferred target in the assignment.

## Architecture

1. Extract EMS CSV data in chunks.
2. Preserve raw source values in a staging table.
3. Apply validation and normalization rules.
4. Route failed rows to a reject quarantine with detailed error messages.
5. Load conformed dimensions first, then the fact table.
6. Capture run-level and step-level ETL audit information.

files:

- `config/settings.json`
- `config/field_mapping.json`
- `sql/001_create_schemas.sql`
- `sql/002_create_staging_and_audit.sql`
- `sql/003_create_dimensions.sql`
- `sql/004_create_fact.sql`
- `sql/005_seed_unknown_members.sql`
- `sql/006_indexes.sql`
- `sql/sqlite_bootstrap.sql`
- `src/etl/pipeline.py`
- `docs/star_schema.svg`
- `docs/source_to_target_mapping.md`

## Model Grain

The primary business process is EMS event intake and operational reporting.

The grain of `fact_ems_event` is:

`one accepted EMS source record per incident/event in the source extract`

### Dimensions

- `dim_date`: calendar attributes for the submission date.
- `dim_time`: time-of-day attributes reused for dispatch, scene arrival, and transport timestamps.
- `dim_patient`: patient demographic and payer context. Implemented as SCD Type 2.
- `dim_agency`: responding agency and unit attributes. Implemented as SCD Type 2.
- `dim_location`: city, state, and ZIP rollup for the incident location.
- `dim_disposition`: complaint, disposition, and response-priority rollup.

### Fact

- `fact_ems_event`: one row per accepted EMS event with duration metrics, mileage, source traceability columns, and foreign keys into the dimensions.

### Unknown Members

Unknown/default members are seeded in the dimensions with surrogate key `0` so facts can remain referentially valid even if optional source data is missing.

## SCD Approach

- `dim_patient`: Type 2 because age/gender/payer combinations may need to be preserved for historical reporting context.
- `dim_agency`: Type 2 because unit assignment or agency naming can change over time.
- `dim_location` and `dim_disposition`: treated as Type 1 style lookup dimensions keyed by a stable source hash.

## Data Quality Rules

The ETL currently enforces these rules:

- Required fields for the event grain must be present.
- Timestamp fields must be valid ISO-8601 values.
- Dispatch must occur before scene arrival, and scene arrival before transport.
- `response_priority`, `disposition_code`, and `patient_gender` must fall in supported value sets.
- `mileage` must be numeric and non-negative.
- `patient_age` must be a whole number between 0 and 120.

Rejected records are written to `audit_etl_reject` with:

- `load_run_id`
- source row number
- record ID
- error type
- error message
- raw payload

## Logging And Error Handling

The ETL writes both to the database audit tables and to `logs/etl_run.log`.

Captured details include:

- run start and end time
- step start and end time
- extracted, staged, accepted, rejected, inserted, and dimension-update counts
- failure messages when a run errors

The pipeline is safe to rerun:

- raw data is staged with a run ID and source row number
- fact rows are upserted by `record_id`
- SCD dimensions only add new versions when tracked attributes actually change
- incremental mode skips already-loaded facts

## Large-Data Considerations

Even though the bundled sample file is small, the design assumes larger volumes:

- chunked CSV ingestion via `batch_size`
- set-based inserts with `executemany`
- low-memory batch processing
- separate staging and warehouse indexing strategy
- incremental-load switch in config
- source-to-target mapping isolated in a config file for easier extension

## How To Run

### 1. Install the dependency

```bash
python -m pip install -r requirements.txt
```

### 2. Run the ETL

```bash
python run_pipeline.py
```

The default configuration uses `data/sample_ems_records.csv` as the source and writes the local demo warehouse to `data/ems_warehouse.db`.

### 3. Run the tests

```bash
python -m pytest
```

## Configuration

`config/settings.json` controls:

- source file path
- local database path
- schema bootstrap file
- batch size
- full vs incremental load mode
- reject cap
- log file path

`config/field_mapping.json` isolates the incoming field names from the canonical names used by the ETL. If the real assessment CSV has different headers, this is the first place to update.

## Assumptions And Decisions

- The attached PDF referenced an EMS sample CSV, but the source file was not available during implementation, so a realistic sample file was included to make the repo runnable.
- SQL Server was treated as the preferred warehouse target, and matching SQL Server DDL scripts are included.
- SQLite is used locally for a simple end-to-end demo without external infrastructure.
- A clearly irrelevant non-functional sentence embedded in the ETL section of the PDF was ignored.

## Submission Checklist

- SQL scripts: included under `sql/`
- ETL code: included under `src/etl/`
- Config files: included under `config/`
- Schema diagram: included under `docs/star_schema.svg`
- Run instructions and design notes: included here and under `docs/source_to_target_mapping.md`
