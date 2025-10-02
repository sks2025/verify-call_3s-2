-- Migration script to change claim_id columns from INTEGER to BIGINT
-- This fixes the issue where claim_id values exceed INTEGER range (2,147,483,647)

-- Update form_submissions table
ALTER TABLE form_submissions 
ALTER COLUMN claim_id TYPE BIGINT;

-- Update meetings table
ALTER TABLE meetings 
ALTER COLUMN claim_id TYPE BIGINT;

-- Update recordings table
ALTER TABLE recordings 
ALTER COLUMN claim_id TYPE BIGINT;

-- Update meetingvideos table
ALTER TABLE meetingvideos 
ALTER COLUMN claim_id TYPE BIGINT;

-- Update images table
ALTER TABLE images 
ALTER COLUMN claim_id TYPE BIGINT;

-- Update locations table
ALTER TABLE locations 
ALTER COLUMN claim_id TYPE BIGINT;

-- Verify the changes
SELECT 
    table_name, 
    column_name, 
    data_type, 
    is_nullable
FROM information_schema.columns 
WHERE table_name IN ('form_submissions', 'meetings', 'recordings', 'meetingvideos', 'images', 'locations') 
AND column_name = 'claim_id'
ORDER BY table_name;
