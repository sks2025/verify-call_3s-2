-- Database migration script to add claim_id columns
-- Run this script to add claim_id columns to images and recordings tables

-- Add claim_id column to images table
ALTER TABLE images 
ADD COLUMN IF NOT EXISTS claim_id BIGINT 
REFERENCES claims(id) ON DELETE SET NULL;

-- Add claim_id column to recordings table  
ALTER TABLE recordings 
ADD COLUMN IF NOT EXISTS claim_id BIGINT 
REFERENCES claims(id) ON DELETE SET NULL;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_images_claim_id ON images(claim_id);
CREATE INDEX IF NOT EXISTS idx_recordings_claim_id ON recordings(claim_id);

-- Verify the changes
SELECT 
    table_name, 
    column_name, 
    data_type, 
    is_nullable
FROM information_schema.columns 
WHERE table_name IN ('images', 'recordings') 
AND column_name = 'claim_id'
ORDER BY table_name;
