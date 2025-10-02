# CORS Fix Plan

## Information Gathered
- Frontend (localhost:3000) making GET request to backend (localhost:5000/api/claims/15616561561)
- Backend has CORS configured in backend/main.py with allow_origins including localhost:3000
- The claim number "15616561561" is treated as ID because it's digits, causing lookup failure
- Error shows 500 Internal Server Error instead of 404, and no CORS headers present
- Exception handler in backend/main.py may not include CORS headers

## Plan
- Modify get_claim in claims.py to treat long digit strings (>5 chars) as claim_number instead of ID
- Update CORS configuration in backend/main.py to allow all origins ["*"]
- Add CORS headers to the HTTPException handler in backend/main.py

## Dependent Files
- backend/app/api/routers/claims.py
- backend/main.py

## Changes Made
- [x] Modified get_claim logic in claims.py to treat digit strings longer than 5 characters as claim_number
- [x] Updated CORS allow_origins to ["*"] in backend/main.py
- [x] Added CORS headers to HTTPException handler in backend/main.py

## Followup Steps
- Restart backend server
- Test API request from frontend
- Verify CORS headers are present in responses
