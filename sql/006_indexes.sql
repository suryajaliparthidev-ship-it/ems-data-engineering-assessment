CREATE INDEX ix_stg_ems_raw_load_run_id
    ON stg.ems_raw (load_run_id, source_row_number);
GO

CREATE INDEX ix_audit_etl_reject_load_run_id
    ON audit.etl_reject (load_run_id, source_row_number);
GO

CREATE UNIQUE INDEX ux_dim_patient_current
    ON dw.dim_patient (patient_id, is_current, source_hash);
GO

CREATE UNIQUE INDEX ux_dim_agency_current
    ON dw.dim_agency (agency_code, unit_id, is_current, source_hash);
GO

CREATE UNIQUE INDEX ux_dim_location_hash
    ON dw.dim_location (source_hash);
GO

CREATE UNIQUE INDEX ux_dim_disposition_hash
    ON dw.dim_disposition (source_hash);
GO

CREATE INDEX ix_fact_ems_event_submission_date
    ON dw.fact_ems_event (submission_date_key, agency_key);
GO

CREATE INDEX ix_fact_ems_event_run
    ON dw.fact_ems_event (load_run_id);
GO
