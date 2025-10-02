#!/bin/bash

# PDF Generation Test Runner
# This script tests the PDF generation with media and location data

echo "======================================"
echo "PDF Generation Test Script"
echo "======================================"
echo ""

# Check if backend is running
echo "Checking if backend is running..."
if curl -s http://localhost:5000/api/pdf/health > /dev/null 2>&1; then
    echo "✓ Backend is running"
else
    echo "✗ Backend is not running!"
    echo "  Please start the backend first:"
    echo "  cd backend && uvicorn app.main:app --reload --port 5000"
    exit 1
fi

echo ""
echo "======================================"
echo "Running PDF Generation Tests"
echo "======================================"
echo ""

# Run the Python test script
python3 test_pdf_with_media.py

echo ""
echo "======================================"
echo "Test completed!"
echo "======================================"
echo ""
echo "Generated PDF files:"
ls -lh claim_*.pdf 2>/dev/null || echo "No PDF files generated"

echo ""
echo "To view a PDF:"
echo "  open claim_report_*.pdf  # macOS"
echo "  xdg-open claim_report_*.pdf  # Linux"
echo ""
