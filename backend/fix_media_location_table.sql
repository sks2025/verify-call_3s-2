-- Fix media_location_data table structure
-- This script adds the missing columns to match the model definition

-- Check if table exists, create if not
CREATE TABLE IF NOT EXISTS media_location_data (
    id SERIAL PRIMARY KEY,
    claim_number VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add missing columns (ignore errors if columns already exist)
DO $$ 
BEGIN
    -- Patient location data
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN patient_latitude DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN patient_longitude DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN patient_address TEXT;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN patient_timestamp TIMESTAMP;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN patient_accuracy DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    -- Doctor location data
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN doctor_latitude DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN doctor_longitude DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN doctor_address TEXT;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN doctor_timestamp TIMESTAMP;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN doctor_accuracy DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    -- Distance data
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN distance_kilometers DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN distance_miles DOUBLE PRECISION;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    -- Status and timestamps
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN status VARCHAR(50);
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN captured_at TIMESTAMP;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
    
    BEGIN
        ALTER TABLE media_location_data ADD COLUMN last_updated TIMESTAMP;
    EXCEPTION
        WHEN duplicate_column THEN NULL;
    END;
END $$;

-- Show final table structure
SELECT 
    column_name, 
    data_type, 
    is_nullable,
    column_default
FROM information_schema.columns 
WHERE table_name = 'media_location_data'
ORDER BY ordinal_position;
