-- VerifyCall Database Initialization Script
-- This script creates the necessary tables and initial data for the application

DROP TABLE IF EXISTS recordings CASCADE;
DROP TABLE IF EXISTS meetings CASCADE;
DROP TABLE IF EXISTS form_submissions CASCADE;
DROP TABLE IF EXISTS claim_details CASCADE;
DROP TABLE IF EXISTS claims CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    
);

CREATE TABLE claims (
    id SERIAL PRIMARY KEY,
    claim_number VARCHAR(100) UNIQUE NOT NULL,
    patient_mobile VARCHAR(20),
    hospital_city VARCHAR(100),
    hospital_state VARCHAR(10),
    language VARCHAR(50),
    s3_urls TEXT,
    status VARCHAR(20) DEFAULT 'open',
    user_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE claim_details (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    claim_number VARCHAR(100) REFERENCES claims(claim_number),
    -- Basic Information
    patient_name VARCHAR(100),
    doj DATE,
    patient_relationship VARCHAR(50),
    mobile_number VARCHAR(20),
    insured_name VARCHAR(100),
    product VARCHAR(100),
    -- Hospital Information
    hospital_name VARCHAR(100),
    hospital_location VARCHAR(100),
    age INTEGER,
    diagnosis TEXT,
    date_of_admission DATE,
    date_of_discharge DATE,
    -- Policy and Employment
    policy_type VARCHAR(50),
    employment_details TEXT,
    -- Informer Details
    informer_name VARCHAR(100),
    informer_relation VARCHAR(50),
    -- Patient and Claim Details
    patient_statement TEXT,
    current_status VARCHAR(50),
    claim_history TEXT,
    other_health_insurance VARCHAR(100),
    -- Medical Details
    treating_doctor VARCHAR(100),
    advance_paid VARCHAR(50),
    room_type VARCHAR(50),
    icu_stay VARCHAR(50),
    tests_done TEXT,
    treatments_given TEXT,
    previous_treatment TEXT,
    past_hospitalizations TEXT,
    past_surgery TEXT,
    covid_vaccination VARCHAR(50),
    social_habits TEXT,
    patient_seen_on_call VARCHAR(50),
    iv_line_active VARCHAR(50),
    patient_joined_on_time VARCHAR(50),
    -- Assessment and Verification
    final_assessment TEXT,
    conclusion_type VARCHAR(50),
    case_received_date DATE,
    vi_completed_date DATE,
    investigating_doctor VARCHAR(100),
    match_score VARCHAR(50),
    geo_location VARCHAR(100),
    -- Document URLs
    aadhar_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE form_submissions (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255),
    notes TEXT,
    latitude FLOAT,
    longitude FLOAT,
    geo_accuracy_m FLOAT,
    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    claim_id BIGINT REFERENCES claims(id)
);

CREATE TABLE IF NOT EXISTS meetings (
    id SERIAL PRIMARY KEY,
    room_name VARCHAR(120) UNIQUE NOT NULL,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    claim_id BIGINT REFERENCES claims(id),
    patient_name VARCHAR(120),
    procedure VARCHAR(200),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recordings (
    id SERIAL PRIMARY KEY,
    meeting_id INTEGER REFERENCES meetings(id),
    s3_key VARCHAR(512) NOT NULL,
    s3_url VARCHAR(1024),
    mime_type VARCHAR(120) NOT NULL,
    duration_sec INTEGER,
    latitude FLOAT,
    longitude FLOAT,
    geo_accuracy_m FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS claim_progress (
    id SERIAL PRIMARY KEY,
    claim_number VARCHAR(100) REFERENCES claims(claim_number) ON DELETE CASCADE,
    current_step INTEGER DEFAULT 1,
    completed_steps TEXT DEFAULT '[]',
    session_id VARCHAR(100),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Form data storage for each step (JSON)
    step1_data TEXT,
    step2_data TEXT,
    step3_data TEXT
);

-- Add missing columns to claim_progress if they don't exist (for existing databases)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'claim_progress' AND column_name = 'step1_data') THEN
        ALTER TABLE claim_progress ADD COLUMN step1_data TEXT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'claim_progress' AND column_name = 'step2_data') THEN
        ALTER TABLE claim_progress ADD COLUMN step2_data TEXT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'claim_progress' AND column_name = 'step3_data') THEN
        ALTER TABLE claim_progress ADD COLUMN step3_data TEXT;        
    END IF;
END $$;
