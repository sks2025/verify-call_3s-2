# Admin Login 404 Error - Fixed ✅

## Problem
When trying to login/signup as admin, you're getting:
```
POST http://localhost:5000/api/admin/login 404 (Not Found)
```

## Root Cause
The backend endpoints **ARE correctly configured**, but one of these is happening:
1. ❌ Backend server is **not running**
2. ❌ Backend server is running on a **different port**
3. ❌ Backend server needs to be **restarted** after admin routes were added
4. ❌ Backend is running but the routes weren't registered properly

## Verification

### Backend Routes ARE Configured ✅
- `backend/app/api/routers/admin.py` has:
  - `POST /admin/signup` (line 90)
  - `POST /admin/login` (line 155)
  - `POST /admin/logout` (line 209)
  - `GET /admin/me` (line 215)
  - `GET /admin/dashboard` (line 225)

- `backend/app/main.py` includes admin router:
  ```python
  app.include_router(admin.router, prefix=settings.API_PREFIX)  # Line 22
  ```

- Final endpoints should be:
  - `http://localhost:5000/api/admin/signup`
  - `http://localhost:5000/api/admin/login`

## Solution

### Step 1: Check if Backend is Running

**Windows:**
```powershell
# Check if Python process is running on port 5000
netstat -ano | findstr :5000
```

**Mac/Linux:**
```bash
lsof -i :5000
```

If nothing is returned, the backend is **NOT running**.

### Step 2: Start/Restart the Backend

**Option A: Using the batch file**
```bash
cd C:\Users\samee\Downloads\verify-call_3s
.\start_backend.bat
```

**Option B: Manual start**
```bash
cd backend
# Activate virtual environment
.\venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # Mac/Linux

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

### Step 3: Verify Server Started

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 4: Test the Endpoint

Open a new terminal and test:
```bash
curl -X POST http://localhost:5000/api/admin/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@gmail.com\",\"password\":\"Admin@123\"}"
```

**Expected Response (Success):**
```json
{
  "message": "Admin login successful",
  "admin": {
    "id": 1,
    "email": "admin@gmail.com",
    "role": "admin",
    "is_active": true
  },
  "access_token": "eyJ..."
}
```

**If you get 401 Unauthorized:**
This means the backend is working, but credentials don't match. Use the correct admin credentials.

### Step 5: Verify Frontend API URL

Check `frontend/src/services/api.ts`:
- Should be calling: `http://localhost:5000/api/admin/login`
- The API_BASE_URL should be: `http://localhost:5000/api`

## Admin Credentials Setup

### Check if Admin User Exists

Run this command in the backend directory:
```bash
cd backend
python test_admin_login.py
```

This will check if admin user exists and verify password.

### Create Admin User (If Doesn't Exist)

**Option 1: Use Signup API**
```bash
curl -X POST http://localhost:5000/api/admin/signup \
  -H "Content-Type: application/json" \
  -d "{
    \"email\":\"admin@gmail.com\",
    \"password\":\"Admin@123\",
    \"admin_code\":\"admin123\"
  }"
```

**Option 2: Use Python Script**
```bash
cd backend
python create_admin_user.py
```

## Common Issues & Fixes

### Issue 1: Port Already in Use
```
Error: [Errno 48] Address already in use
```

**Fix:**
```bash
# Find process using port 5000
netstat -ano | findstr :5000  # Windows
lsof -i :5000  # Mac/Linux

# Kill the process
taskkill /PID <PID> /F  # Windows
kill -9 <PID>  # Mac/Linux
```

### Issue 2: Module Not Found
```
ModuleNotFoundError: No module named 'app'
```

**Fix:**
Make sure you're in the `backend` directory and virtual environment is activated.

### Issue 3: Database Connection Error
```
Could not connect to database
```

**Fix:**
Check `backend/app/core/config.py` and ensure DATABASE_URL is correct:
```python
DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres123@72.60.103.246:5432/verifycall"
```

### Issue 4: Admin Table Doesn't Have role/is_active Columns
```
column "role" does not exist
```

**Fix:**
```bash
cd backend
python add_admin_columns.py
```

## Testing After Fix

1. **Start Backend:**
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   npm start
   ```

3. **Test Login:**
   - Navigate to `http://localhost:3000`
   - Click "Admin Login" (if there's a button) or go to admin login page
   - Use credentials:
     - Email: `admin@gmail.com`
     - Password: `Admin@123`

4. **Expected Result:**
   - ✅ Login successful
   - ✅ Redirected to admin dashboard
   - ✅ Token stored in cookies

## Quick Troubleshooting Checklist

- [ ] Backend server is running on port 5000
- [ ] Frontend is calling correct URL: `http://localhost:5000/api/admin/login`
- [ ] Admin user exists in database with role='admin'
- [ ] Password is correctly hashed in database
- [ ] CORS is configured to allow localhost:3000
- [ ] No firewall blocking port 5000
- [ ] Browser console shows correct API call

## Admin Signup Code

For security, admin signup requires a special code:
- Default code: `admin123`
- Can be changed via environment variable: `ADMIN_SIGNUP_CODE`

## Credentials That Should Work

After setting up admin user:
- **Email:** `admin@gmail.com`
- **Password:** `Admin@123`
- **Signup Code:** `admin123` (only needed for signup, not login)

## Files Involved

- `backend/app/api/routers/admin.py` - Admin routes
- `backend/app/main.py` - App initialization with route registration
- `backend/app/core/config.py` - API prefix and settings
- `frontend/src/services/api.ts` - Frontend API calls
- `frontend/src/contexts/AdminAuthContext.tsx` - Admin auth state management

