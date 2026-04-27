SET IDENTITY_INSERT dw.dim_patient ON;
INSERT INTO dw.dim_patient (
    patient_key,
    patient_id,
    patient_age,
    patient_gender,
    payer_type,
    effective_start_at,
    effective_end_at,
    is_current,
    source_hash
)
VALUES (
    0,
    'UNKNOWN',
    NULL,
    'Unknown',
    'Unknown',
    '1900-01-01',
    '9999-12-31',
    1,
    'UNKNOWN'
);
SET IDENTITY_INSERT dw.dim_patient OFF;
GO

SET IDENTITY_INSERT dw.dim_agency ON;
INSERT INTO dw.dim_agency (
    agency_key,
    agency_code,
    agency_name,
    unit_id,
    unit_type,
    effective_start_at,
    effective_end_at,
    is_current,
    source_hash
)
VALUES (
    0,
    'UNKNOWN',
    'Unknown Agency',
    'UNKNOWN',
    'Unknown',
    '1900-01-01',
    '9999-12-31',
    1,
    'UNKNOWN'
);
SET IDENTITY_INSERT dw.dim_agency OFF;
GO

SET IDENTITY_INSERT dw.dim_location ON;
INSERT INTO dw.dim_location (location_key, incident_city, incident_state, zip_code, source_hash)
VALUES (0, 'Unknown', 'Unknown', 'Unknown', 'UNKNOWN');
SET IDENTITY_INSERT dw.dim_location OFF;
GO

SET IDENTITY_INSERT dw.dim_disposition ON;
INSERT INTO dw.dim_disposition (disposition_key, complaint_code, disposition_code, response_priority, source_hash)
VALUES (0, 'UNKNOWN', 'UNKNOWN', 'UNKNOWN', 'UNKNOWN');
SET IDENTITY_INSERT dw.dim_disposition OFF;
GO

INSERT INTO dw.dim_date (
    date_key,
    full_date,
    day_number,
    month_number,
    month_name,
    quarter_number,
    year_number,
    is_weekend
)
VALUES (0, '1900-01-01', 1, 1, 'Unknown', 1, 1900, 0);
GO

INSERT INTO dw.dim_time (time_key, full_time, hour_number, minute_number)
VALUES (0, '00:00:00', 0, 0);
GO
