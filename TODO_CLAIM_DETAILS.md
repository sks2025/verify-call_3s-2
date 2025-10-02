# TODO: Change claim_id to claim_number in claim_details table

## Information Gathered
- claim_details table currently has claim_id INTEGER REFERENCES claims(id)
- claims table has claim_number VARCHAR(100) UNIQUE
- The user wants claim_details to use claim_number instead of claim_id for joining with claims table
- This requires updating database schema, models, schemas, and API router

## Plan
- [x] Update backend/init_db.sql: change claim_id to claim_number VARCHAR(100) REFERENCES claims(claim_number)
- [x] Update backend/app/db/models.py: change claim_id to claim_number in ClaimDetails model
- [x] Update backend/app/db/schemas.py: update ClaimDetailsCreate if needed
- [x] Update backend/app/api/routers/claims.py: change endpoint to use claim_number, update queries
- [x] Update backend/app/services/backend_pdf.py: change 'claim_id' to 'claim_number' in PDF generation

## Dependent Files
- [x] backend/init_db.sql
- [x] backend/app/db/models.py
- [x] backend/app/db/schemas.py
- [x] backend/app/api/routers/claims.py
- [x] backend/app/services/backend_pdf.py

## Followup Steps
- [ ] Test the API endpoints after changes
- [ ] Run database migration if needed
