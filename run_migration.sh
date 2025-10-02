#!/bin/bash

echo "🚀 Running database migration to add claim_id columns..."
echo "=================================================="

# Check if we're in the backend directory
if [ ! -f "app/main.py" ]; then
    echo "❌ Please run this script from the backend directory"
    exit 1
fi

# Check if Python virtual environment exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
fi

# Run the migration script
echo "🔄 Running migration script..."
python add_claim_id_columns.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Migration completed successfully!"
    echo "💡 You can now test the API with claim_id parameters."
else
    echo ""
    echo "❌ Migration failed. Please check the error messages above."
    echo "🔧 You can also try running the SQL script manually:"
    echo "   psql -d your_database -f add_claim_id_columns.sql"
fi
