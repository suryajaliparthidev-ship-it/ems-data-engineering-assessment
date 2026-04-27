CREATE TABLE stg.ems_raw (
    staging_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    load_run_id BIGINT NOT NULL,
    source_file_name NVARCHAR(260) NOT NULL,
    source_row_number INT NOT NULL,
    record_id NVARCHAR(50) NULL,
    submission_timestamp NVARCHAR(50) NULL,
    incident_number NVARCHAR(50) NULL,
    patient_id NVARCHAR(50) NULL,
    agency_code NVARCHAR(50) NULL,
    agency_name NVARCHAR(200) NULL,
    unit_id NVARCHAR(50) NULL,
    unit_type NVARCHAR(50) NULL,
    dispatch_timestamp NVARCHAR(50) NULL,
    scene_arrival_timestamp NVARCHAR(50) NULL,
    transport_timestamp NVARCHAR(50) NULL,
    incident_city NVARCHAR(100) NULL,
    incident_state NVARCHAR(50) NULL,
    zip_code NVARCHAR(20) NULL,
    response_priority NVARCHAR(50) NULL,
    complaint_code NVARCHAR(100) NULL,
    disposition_code NVARCHAR(100) NULL,
    mileage NVARCHAR(50) NULL,
    patient_age NVARCHAR(50) NULL,
    patient_gender NVARCHAR(20) NULL,
    payer_type NVARCHAR(50) NULL,
    raw_payload NVARCHAR(MAX) NOT NULL,
    inserted_at DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

CREATE TABLE audit.etl_run (
    load_run_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    run_started_at DATETIME2(0) NOT NULL,
    run_finished_at DATETIME2(0) NULL,
    environment_name NVARCHAR(30) NOT NULL,
    load_mode NVARCHAR(20) NOT NULL,
    source_file_name NVARCHAR(260) NOT NULL,
    status NVARCHAR(20) NOT NULL,
    extracted_row_count INT NOT NULL DEFAULT 0,
    staged_row_count INT NOT NULL DEFAULT 0,
    accepted_row_count INT NOT NULL DEFAULT 0,
    rejected_row_count INT NOT NULL DEFAULT 0,
    inserted_fact_count INT NOT NULL DEFAULT 0,
    updated_dimension_count INT NOT NULL DEFAULT 0,
    error_message NVARCHAR(4000) NULL
);
GO

CREATE TABLE audit.etl_step_log (
    step_log_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    load_run_id BIGINT NOT NULL,
    step_name NVARCHAR(100) NOT NULL,
    step_started_at DATETIME2(0) NOT NULL,
    step_finished_at DATETIME2(0) NULL,
    status NVARCHAR(20) NOT NULL,
    row_count INT NULL,
    message NVARCHAR(4000) NULL,
    CONSTRAINT fk_etl_step_log_run
        FOREIGN KEY (load_run_id) REFERENCES audit.etl_run(load_run_id)
);
GO

CREATE TABLE audit.etl_reject (
    reject_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    load_run_id BIGINT NOT NULL,
    source_row_number INT NOT NULL,
    record_id NVARCHAR(50) NULL,
    error_type NVARCHAR(100) NOT NULL,
    error_message NVARCHAR(4000) NOT NULL,
    raw_payload NVARCHAR(MAX) NOT NULL,
    rejected_at DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_etl_reject_run
        FOREIGN KEY (load_run_id) REFERENCES audit.etl_run(load_run_id)
);
GO
