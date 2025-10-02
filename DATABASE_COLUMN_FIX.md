# Database Column Error Fix

## Problem
The PDF API was failing with the error:
```
column media_location_data.latitude does not exist
```

## Root Cause
The `MediaLocationData` model in the code had different column names than what was actually being stored in the database. The code was trying to access `latitude` and `longitude` columns, but the actual data was being stored with `patient_latitude` and `patient_longitude` column names.

## Solution

### 1. Updated Model Definition
Fixed the `MediaLocationData` model in `/backend/app/db/models.py` to include all the correct columns:

```python
class MediaLocationData(Base):
    __tablename__ = "media_location_data"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Patient location data
    patient_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    patient_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    patient_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    patient_timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    patient_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Doctor location data
    doctor_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    doctor_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    doctor_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    doctor_timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    doctor_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Distance data
    distance_kilometers: Mapped[float | None] = mapped_column(Float, nullable=True)
    distance_miles: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Status and timestamps
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_updated: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

### 2. Updated Code References
Fixed all code references to use the correct column names:

- **PDF Generator** (`/backend/app/services/pdf_generator.py`): Updated to use `patient_latitude`, `patient_longitude`, etc.
- **Claims Router** (`/backend/app/api/routers/claims.py`): Updated preview endpoint to use correct column names

### 3. Database Migration
Created migration scripts to update the existing database table:

#### Option 1: Python Migration Script
```bash
cd backend
python3 fix_media_location_table.py
```

#### Option 2: SQL Migration Script
```bash
psql -d your_database -f backend/fix_media_location_table.sql
```

## Files Modified

1. **`/backend/app/db/models.py`** - Updated MediaLocationData model
2. **`/backend/app/services/pdf_generator.py`** - Fixed column references
3. **`/backend/app/api/routers/claims.py`** - Fixed column references in preview endpoint

## Files Created

1. **`/backend/fix_media_location_table.py`** - Python migration script
2. **`/backend/fix_media_location_table.sql`** - SQL migration script
3. **`/test_database_fix.py`** - Test script to verify the fix

## Testing

Run the test script to verify the fix:
```bash
python3 test_database_fix.py
```

## Expected Results

After applying the fix:
- ✅ No more "column does not exist" errors
- ✅ PDF generation works correctly
- ✅ Claim preview endpoints work
- ✅ Google Maps integration works with location data
- ✅ All media data is properly displayed in PDFs

## Database Schema

The `media_location_data` table now has the following structure:

| Column | Type | Description |
|--------|------|-------------|
| id | SERIAL PRIMARY KEY | Auto-incrementing ID |
| claim_number | VARCHAR(100) | Reference to claim |
| patient_latitude | DOUBLE PRECISION | Patient's latitude |
| patient_longitude | DOUBLE PRECISION | Patient's longitude |
| patient_address | TEXT | Patient's address |
| patient_timestamp | TIMESTAMP | When location was captured |
| patient_accuracy | DOUBLE PRECISION | Location accuracy in meters |
| doctor_latitude | DOUBLE PRECISION | Doctor's latitude |
| doctor_longitude | DOUBLE PRECISION | Doctor's longitude |
| doctor_address | TEXT | Doctor's address |
| doctor_timestamp | TIMESTAMP | When doctor location was captured |
| doctor_accuracy | DOUBLE PRECISION | Doctor location accuracy |
| distance_kilometers | DOUBLE PRECISION | Distance between patient and doctor |
| distance_miles | DOUBLE PRECISION | Distance in miles |
| status | VARCHAR(50) | Location verification status |
| captured_at | TIMESTAMP | When data was captured |
| last_updated | TIMESTAMP | When data was last updated |
| created_at | TIMESTAMP | Record creation time |

## Troubleshooting

If you still see errors after applying the fix:

1. **Check database connection**: Ensure the database is running and accessible
2. **Run migration**: Make sure the database migration was applied successfully
3. **Restart backend**: Restart the FastAPI backend to pick up model changes
4. **Check logs**: Look at the backend logs for any remaining errors

## Verification

To verify the fix is working:

1. **Test preview endpoint**:
   ```bash
   curl http://localhost:5000/api/claims/123456789/preview
   ```

2. **Test PDF generation**:
   ```bash
   curl http://localhost:5000/api/claims/123456789/pdf -o test.pdf
   ```

3. **Check for errors**: No more "column does not exist" errors should appear in the logs
