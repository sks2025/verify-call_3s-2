# Running VerifyCall Locally Without Docker

This guide explains how to run the VerifyCall application locally on your machine without using Docker.

## Prerequisites

- Python 3.11 installed (Windows users can install via winget or from python.org)
- Node.js and npm installed (for frontend)
- PostgreSQL installed and running locally (optional, SQLite is default for local dev)
- Git installed (optional)

## Backend Setup

1. Navigate to the backend directory:

```bash
cd backend
```

2. Create and activate a Python virtual environment:

- On Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

- On Windows (cmd):

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

3. Install backend dependencies:

```bash
pip install -r requirements.txt
```

4. The backend is configured to use SQLite by default for local development. If you want to use PostgreSQL locally, update the `DATABASE_URL` environment variable accordingly.

5. Run the backend FastAPI server:

```bash
python main.py
```

The backend server will start on `http://localhost:5000` by default.

## Frontend Setup

1. Navigate to the frontend directory:

```bash
cd ../frontend
```

2. Install frontend dependencies:

```bash
npm install
```

3. Create a `.env` file in the `frontend` directory with the following content:

```
REACT_APP_API_URL=http://localhost:5000
```

4. Start the React development server:

```bash
npm start
```

The frontend will be available at `http://localhost:3000`.

## Notes

- The backend uses SQLite by default for ease of local setup. For production or more advanced local setups, configure PostgreSQL and update the `DATABASE_URL` accordingly.
- The frontend connects to the backend API at `http://localhost:5000` by default.
- If you encounter any issues, ensure environment variables are set correctly and dependencies are installed.

## Summary

- Backend runs on port 5000
- Frontend runs on port 3000
- No Docker required for local development

Happy coding!
