CREATE TABLE dw.dim_date (
    date_key INT NOT NULL PRIMARY KEY,
    full_date DATE NOT NULL,
    day_number TINYINT NOT NULL,
    month_number TINYINT NOT NULL,
    month_name NVARCHAR(20) NOT NULL,
    quarter_number TINYINT NOT NULL,
    year_number SMALLINT NOT NULL,
    is_weekend BIT NOT NULL
);
GO

CREATE TABLE dw.dim_time (
    time_key INT NOT NULL PRIMARY KEY,
    full_time TIME(0) NOT NULL,
    hour_number TINYINT NOT NULL,
    minute_number TINYINT NOT NULL
);
GO

CREATE TABLE dw.dim_patient (
    patient_key INT IDENTITY(1,1) PRIMARY KEY,
    patient_id NVARCHAR(50) NOT NULL,
    patient_age INT NULL,
    patient_gender NVARCHAR(20) NULL,
    payer_type NVARCHAR(50) NULL,
    effective_start_at DATETIME2(0) NOT NULL,
    effective_end_at DATETIME2(0) NOT NULL,
    is_current BIT NOT NULL,
    source_hash NVARCHAR(64) NOT NULL
);
GO

CREATE TABLE dw.dim_agency (
    agency_key INT IDENTITY(1,1) PRIMARY KEY,
    agency_code NVARCHAR(50) NOT NULL,
    agency_name NVARCHAR(200) NULL,
    unit_id NVARCHAR(50) NULL,
    unit_type NVARCHAR(50) NULL,
    effective_start_at DATETIME2(0) NOT NULL,
    effective_end_at DATETIME2(0) NOT NULL,
    is_current BIT NOT NULL,
    source_hash NVARCHAR(64) NOT NULL
);
GO

CREATE TABLE dw.dim_location (
    location_key INT IDENTITY(1,1) PRIMARY KEY,
    incident_city NVARCHAR(100) NOT NULL,
    incident_state NVARCHAR(50) NOT NULL,
    zip_code NVARCHAR(20) NOT NULL,
    source_hash NVARCHAR(64) NOT NULL
);
GO

CREATE TABLE dw.dim_disposition (
    disposition_key INT IDENTITY(1,1) PRIMARY KEY,
    complaint_code NVARCHAR(100) NOT NULL,
    disposition_code NVARCHAR(100) NOT NULL,
    response_priority NVARCHAR(50) NOT NULL,
    source_hash NVARCHAR(64) NOT NULL
);
GO
