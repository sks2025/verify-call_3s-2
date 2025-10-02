#!/bin/bash

# Quick migration script to fix the claim_id INTEGER to BIGINT issue
# This will resolve the "integer out of range" error

echo "🚀 Running claim_id migration from INTEGER to BIGINT..."
echo "This will fix the 'integer out of range' error for large claim_id values"
echo ""

# Check if we have the required environment variables
if [ -z "$DATABASE_URL" ]; then
    echo "❌ Error: DATABASE_URL environment variable is not set"
    echo ""
    echo "Please set it to your PostgreSQL connection string:"
    echo "export DATABASE_URL='postgresql://user:password@localhost:5432/dbname'"
    echo ""
    echo "Or if using Docker:"
    echo "export DATABASE_URL='postgresql://postgres:password@localhost:5432/verifycall'"
    exit 1
fi

echo "📊 Database URL: $DATABASE_URL"
echo ""

# Run the migration
echo "🔄 Executing migration..."
psql "$DATABASE_URL" -f backend/migrate_claim_id_to_bigint.sql

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Migration completed successfully!"
    echo ""
    echo "🎉 The following changes have been applied:"
    echo "   - form_submissions.claim_id: INTEGER → BIGINT"
    echo "   - meetings.claim_id: INTEGER → BIGINT"
    echo "   - recordings.claim_id: INTEGER → BIGINT"
    echo "   - meetingvideos.claim_id: INTEGER → BIGINT"
    echo "   - images.claim_id: INTEGER → BIGINT"
    echo "   - locations.claim_id: INTEGER → BIGINT"
    echo ""
    echo "💡 Large claim_id values (like 123456654321) can now be stored successfully!"
    echo "🔄 Please restart your backend server to ensure the changes take effect."
else
    echo ""
    echo "❌ Migration failed. Please check the error messages above."
    echo ""
    echo "Common issues:"
    echo "   - Database connection problems"
    echo "   - Insufficient permissions"
    echo "   - Tables don't exist yet"
    echo ""
    echo "If tables don't exist, you may need to run the database initialization first:"
    echo "psql \$DATABASE_URL -f backend/init_db_fixed.sql"
    exit 1
fi
