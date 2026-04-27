CREATE TABLE IF NOT EXISTS stg_ems_raw (
    staging_id INTEGER PRIMARY KEY AUTOINCREMENT,
    load_run_id INTEGER NOT NULL,
    source_file_name TEXT NOT NULL,
    source_row_number INTEGER NOT NULL,
    record_id TEXT,
    submission_timestamp TEXT,
    incident_number TEXT,
    patient_id TEXT,
    agency_code TEXT,
    agency_name TEXT,
    unit_id TEXT,
    unit_type TEXT,
    dispatch_timestamp TEXT,
    scene_arrival_timestamp TEXT,
    transport_timestamp TEXT,
    incident_city TEXT,
    incident_state TEXT,
    zip_code TEXT,
    response_priority TEXT,
    complaint_code TEXT,
    disposition_code TEXT,
    mileage TEXT,
    patient_age TEXT,
    patient_gender TEXT,
    payer_type TEXT,
    raw_payload TEXT NOT NULL,
    inserted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_etl_run (
    load_run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_started_at TEXT NOT NULL,
    run_finished_at TEXT,
    environment_name TEXT NOT NULL,
    load_mode TEXT NOT NULL,
    source_file_name TEXT NOT NULL,
    status TEXT NOT NULL,
    extracted_row_count INTEGER NOT NULL DEFAULT 0,
    staged_row_count INTEGER NOT NULL DEFAULT 0,
    accepted_row_count INTEGER NOT NULL DEFAULT 0,
    rejected_row_count INTEGER NOT NULL DEFAULT 0,
    inserted_fact_count INTEGER NOT NULL DEFAULT 0,
    updated_dimension_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS audit_etl_step_log (
    step_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    load_run_id INTEGER NOT NULL,
    step_name TEXT NOT NULL,
    step_started_at TEXT NOT NULL,
    step_finished_at TEXT,
    status TEXT NOT NULL,
    row_count INTEGER,
    message TEXT,
    FOREIGN KEY (load_run_id) REFERENCES audit_etl_run(load_run_id)
);

CREATE TABLE IF NOT EXISTS audit_etl_reject (
    reject_id INTEGER PRIMARY KEY AUTOINCREMENT,
    load_run_id INTEGER NOT NULL,
    source_row_number INTEGER NOT NULL,
    record_id TEXT,
    error_type TEXT NOT NULL,
    error_message TEXT NOT NULL,
    raw_payload TEXT NOT NULL,
    rejected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (load_run_id) REFERENCES audit_etl_run(load_run_id)
);

CREATE TABLE IF NOT EXISTS dw_dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL,
    day_number INTEGER NOT NULL,
    month_number INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    quarter_number INTEGER NOT NULL,
    year_number INTEGER NOT NULL,
    is_weekend INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS dw_dim_time (
    time_key INTEGER PRIMARY KEY,
    full_time TEXT NOT NULL,
    hour_number INTEGER NOT NULL,
    minute_number INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS dw_dim_patient (
    patient_key INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT NOT NULL,
    patient_age INTEGER,
    patient_gender TEXT,
    payer_type TEXT,
    effective_start_at TEXT NOT NULL,
    effective_end_at TEXT NOT NULL,
    is_current INTEGER NOT NULL,
    source_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dw_dim_agency (
    agency_key INTEGER PRIMARY KEY AUTOINCREMENT,
    agency_code TEXT NOT NULL,
    agency_name TEXT,
    unit_id TEXT,
    unit_type TEXT,
    effective_start_at TEXT NOT NULL,
    effective_end_at TEXT NOT NULL,
    is_current INTEGER NOT NULL,
    source_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dw_dim_location (
    location_key INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_city TEXT NOT NULL,
    incident_state TEXT NOT NULL,
    zip_code TEXT NOT NULL,
    source_hash TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dw_dim_disposition (
    disposition_key INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_code TEXT NOT NULL,
    disposition_code TEXT NOT NULL,
    response_priority TEXT NOT NULL,
    source_hash TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dw_fact_ems_event (
    ems_event_key INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id TEXT NOT NULL UNIQUE,
    incident_number TEXT NOT NULL,
    submission_timestamp TEXT NOT NULL,
    submission_date_key INTEGER NOT NULL,
    dispatch_time_key INTEGER NOT NULL,
    scene_arrival_time_key INTEGER NOT NULL,
    transport_time_key INTEGER NOT NULL,
    patient_key INTEGER NOT NULL,
    agency_key INTEGER NOT NULL,
    location_key INTEGER NOT NULL,
    disposition_key INTEGER NOT NULL,
    load_run_id INTEGER NOT NULL,
    source_file_name TEXT NOT NULL,
    source_row_number INTEGER NOT NULL,
    mileage REAL,
    response_minutes INTEGER,
    scene_minutes INTEGER,
    transport_minutes INTEGER,
    inserted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_date_key) REFERENCES dw_dim_date(date_key),
    FOREIGN KEY (dispatch_time_key) REFERENCES dw_dim_time(time_key),
    FOREIGN KEY (scene_arrival_time_key) REFERENCES dw_dim_time(time_key),
    FOREIGN KEY (transport_time_key) REFERENCES dw_dim_time(time_key),
    FOREIGN KEY (patient_key) REFERENCES dw_dim_patient(patient_key),
    FOREIGN KEY (agency_key) REFERENCES dw_dim_agency(agency_key),
    FOREIGN KEY (location_key) REFERENCES dw_dim_location(location_key),
    FOREIGN KEY (disposition_key) REFERENCES dw_dim_disposition(disposition_key),
    FOREIGN KEY (load_run_id) REFERENCES audit_etl_run(load_run_id)
);

INSERT OR IGNORE INTO dw_dim_date (
    date_key,
    full_date,
    day_number,
    month_number,
    month_name,
    quarter_number,
    year_number,
    is_weekend
) VALUES (0, '1900-01-01', 1, 1, 'Unknown', 1, 1900, 0);

INSERT OR IGNORE INTO dw_dim_time (
    time_key,
    full_time,
    hour_number,
    minute_number
) VALUES (0, '00:00:00', 0, 0);

INSERT OR IGNORE INTO dw_dim_patient (
    patient_key,
    patient_id,
    patient_age,
    patient_gender,
    payer_type,
    effective_start_at,
    effective_end_at,
    is_current,
    source_hash
) VALUES (0, 'UNKNOWN', NULL, 'Unknown', 'Unknown', '1900-01-01', '9999-12-31', 1, 'UNKNOWN');

INSERT OR IGNORE INTO dw_dim_agency (
    agency_key,
    agency_code,
    agency_name,
    unit_id,
    unit_type,
    effective_start_at,
    effective_end_at,
    is_current,
    source_hash
) VALUES (0, 'UNKNOWN', 'Unknown Agency', 'UNKNOWN', 'Unknown', '1900-01-01', '9999-12-31', 1, 'UNKNOWN');

INSERT OR IGNORE INTO dw_dim_location (
    location_key,
    incident_city,
    incident_state,
    zip_code,
    source_hash
) VALUES (0, 'Unknown', 'Unknown', 'Unknown', 'UNKNOWN');

INSERT OR IGNORE INTO dw_dim_disposition (
    disposition_key,
    complaint_code,
    disposition_code,
    response_priority,
    source_hash
) VALUES (0, 'UNKNOWN', 'UNKNOWN', 'UNKNOWN', 'UNKNOWN');

CREATE INDEX IF NOT EXISTS ix_stg_ems_raw_run
    ON stg_ems_raw (load_run_id, source_row_number);

CREATE INDEX IF NOT EXISTS ix_audit_etl_reject_run
    ON audit_etl_reject (load_run_id, source_row_number);

CREATE INDEX IF NOT EXISTS ix_dim_patient_current
    ON dw_dim_patient (patient_id, is_current);

CREATE INDEX IF NOT EXISTS ix_dim_agency_current
    ON dw_dim_agency (agency_code, unit_id, is_current);

CREATE INDEX IF NOT EXISTS ix_fact_ems_event_date
    ON dw_fact_ems_event (submission_date_key, agency_key);
