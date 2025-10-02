#!/bin/bash

# Script to run the claim_id migration from INTEGER to BIGINT
# This fixes the issue where claim_id values exceed INTEGER range

echo "Starting claim_id migration from INTEGER to BIGINT..."

# Check if database connection parameters are set
if [ -z "$DATABASE_URL" ]; then
    echo "Error: DATABASE_URL environment variable is not set"
    echo "Please set it to your PostgreSQL connection string"
    echo "Example: export DATABASE_URL='postgresql://user:password@localhost:5432/dbname'"
    exit 1
fi

# Run the migration
echo "Running migration script..."
psql "$DATABASE_URL" -f backend/migrate_claim_id_to_bigint.sql

if [ $? -eq 0 ]; then
    echo "Migration completed successfully!"
    echo "All claim_id columns have been changed from INTEGER to BIGINT"
else
    echo "Migration failed. Please check the error messages above."
    exit 1
fi
