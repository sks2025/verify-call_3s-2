# TODO: Fix Backend Errors

## Issues to Resolve
1. Deprecation Warning: Replace @app.on_event("startup") with lifespan in main.py
2. Authentication Errors: Fix bcrypt/passlib configuration in auth.py
3. Missing DB Columns: Add step1_data, step2_data, step3_data to claim_progress table
4. Schema Mismatch: Add step data fields to ClaimProgressCreate schema
5. Missing JWT Config: Document required Jitsi env vars

## Implementation Steps
- [x] Update backend/main.py to use lifespan events
- [x] Fix backend/app/auth.py CryptContext configuration
- [x] Update backend/app/db/schemas.py to include step data in ClaimProgressCreate
- [x] Add ALTER TABLE statements to backend/init_db_fixed.sql
- [x] Run init_db_fixed.sql to add missing columns to existing DB
- [ ] Restart backend and test functionality

## Testing
- [x] Test login functionality
- [x] Test claim progress updates
- [x] Test video call creation

## Frontend Updates
- [x] Add fetchMediaData function to claimsAPI in frontend/src/services/api.ts
- [x] Update "Continue to Claim Details" button in MultiStepForm.tsx to call fetchMediaData before proceeding
