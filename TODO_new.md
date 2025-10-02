# Implementation Plan: MultiStepForm Enhancements

## Features to Implement:
1. Add "Go Back to Edit" button in Preview section (allows editing any field except claim_number)
2. Add confirmation dialog before submitting verification
3. Update claim status to "closed" when verification is submitted
4. Reflect updated status in Dashboard

## Implementation Steps:

### 1. Backend Changes ✅ COMPLETED
- [x] Add new endpoint in claims.py to update claim status to "closed"
- [x] Add API function in api.ts for updating claim status

### 2. Frontend Changes
- [ ] Update MultiStepForm.tsx to add "Go Back to Edit" button in Preview section
- [ ] Create confirmation dialog component for verification submission
- [ ] Update form submission logic to call status update API
- [ ] Handle form state management for going back to edit mode

### 3. Testing
- [ ] Test go-back functionality ensures only claim_number is non-editable
- [ ] Test confirmation dialog displays appropriate information
- [ ] Test claim status updates correctly to "closed"
- [ ] Verify Dashboard reflects updated status immediately
- [ ] Test complete workflow from form submission to status update

## Files Modified:
- ✅ `backend/app/api/routers/claims.py` - Added status update endpoint
- ✅ `frontend/src/services/api.ts` - Added API function for status update
- [ ] `frontend/src/pages/MultiStepForm.tsx` - Main form component updates
