#!/bin/bash

# PDF API Test Script using cURL
# Tests all PDF endpoints with cURL commands

BASE_URL="http://localhost:5000"
PDF_BASE="$BASE_URL/api/pdf"

echo "PDF API cURL Test Script"
echo "========================"
echo "Base URL: $BASE_URL"
echo "PDF API Base: $PDF_BASE"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

print_header() {
    echo -e "\n${BLUE}=== $1 ===${NC}"
}

# Test 1: Health Check
print_header "Testing PDF Service Health"
echo "curl -X GET $PDF_BASE/health"
response=$(curl -s -w "\n%{http_code}" "$PDF_BASE/health")
http_code=$(echo "$response" | tail -n1)
response_body=$(echo "$response" | head -n -1)

if [ "$http_code" -eq 200 ]; then
    print_success "Health check passed"
    echo "$response_body" | jq '.' 2>/dev/null || echo "$response_body"
else
    print_error "Health check failed with status $http_code"
    echo "$response_body"
fi

# Test 2: Claim Preview
print_header "Testing Claim Preview"
CLAIM_NUMBER="CLM001"
echo "curl -X GET $PDF_BASE/claim/$CLAIM_NUMBER/preview"
response=$(curl -s -w "\n%{http_code}" "$PDF_BASE/claim/$CLAIM_NUMBER/preview")
http_code=$(echo "$response" | tail -n1)
response_body=$(echo "$response" | head -n -1)

if [ "$http_code" -eq 200 ]; then
    print_success "Claim preview successful"
    echo "$response_body" | jq '.' 2>/dev/null || echo "$response_body"
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found (expected for test data)"
else
    print_error "Claim preview failed with status $http_code"
    echo "$response_body"
fi

# Test 3: PDF Generation - Full Report
print_header "Testing PDF Generation (Full Report)"
echo "curl -X GET $PDF_BASE/claim/$CLAIM_NUMBER/report -o test_report_$CLAIM_NUMBER.pdf"
response=$(curl -s -w "%{http_code}" "$PDF_BASE/claim/$CLAIM_NUMBER/report" -o "test_report_$CLAIM_NUMBER.pdf")
http_code="$response"

if [ "$http_code" -eq 200 ]; then
    if [ -f "test_report_$CLAIM_NUMBER.pdf" ]; then
        file_size=$(stat -f%z "test_report_$CLAIM_NUMBER.pdf" 2>/dev/null || stat -c%s "test_report_$CLAIM_NUMBER.pdf" 2>/dev/null)
        print_success "PDF report generated successfully"
        print_info "File size: $file_size bytes"
        print_info "Saved as: test_report_$CLAIM_NUMBER.pdf"
    else
        print_error "PDF file was not created"
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found (expected for test data)"
else
    print_error "PDF generation failed with status $http_code"
fi

# Test 4: PDF Generation - Simple Report
print_header "Testing PDF Generation (Simple Report)"
echo "curl -X GET $PDF_BASE/claim/$CLAIM_NUMBER/simple -o test_simple_$CLAIM_NUMBER.pdf"
response=$(curl -s -w "%{http_code}" "$PDF_BASE/claim/$CLAIM_NUMBER/simple" -o "test_simple_$CLAIM_NUMBER.pdf")
http_code="$response"

if [ "$http_code" -eq 200 ]; then
    if [ -f "test_simple_$CLAIM_NUMBER.pdf" ]; then
        file_size=$(stat -f%z "test_simple_$CLAIM_NUMBER.pdf" 2>/dev/null || stat -c%s "test_simple_$CLAIM_NUMBER.pdf" 2>/dev/null)
        print_success "Simple PDF report generated successfully"
        print_info "File size: $file_size bytes"
        print_info "Saved as: test_simple_$CLAIM_NUMBER.pdf"
    else
        print_error "Simple PDF file was not created"
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found (expected for test data)"
else
    print_error "Simple PDF generation failed with status $http_code"
fi

# Test 5: PDF Generation with Parameters
print_header "Testing PDF Generation with Parameters"
echo "curl -X GET '$PDF_BASE/claim/$CLAIM_NUMBER/report?include_images=false&include_maps=true' -o test_with_params_$CLAIM_NUMBER.pdf"
response=$(curl -s -w "%{http_code}" "$PDF_BASE/claim/$CLAIM_NUMBER/report?include_images=false&include_maps=true" -o "test_with_params_$CLAIM_NUMBER.pdf")
http_code="$response"

if [ "$http_code" -eq 200 ]; then
    if [ -f "test_with_params_$CLAIM_NUMBER.pdf" ]; then
        file_size=$(stat -f%z "test_with_params_$CLAIM_NUMBER.pdf" 2>/dev/null || stat -c%s "test_with_params_$CLAIM_NUMBER.pdf" 2>/dev/null)
        print_success "PDF with parameters generated successfully"
        print_info "File size: $file_size bytes"
        print_info "Saved as: test_with_params_$CLAIM_NUMBER.pdf"
    else
        print_error "PDF with parameters file was not created"
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found (expected for test data)"
else
    print_error "PDF with parameters generation failed with status $http_code"
fi

# Test 6: Test with different claim numbers
print_header "Testing with Different Claim Numbers"
CLAIM_NUMBERS=("CLM002" "CLM123456" "TEST_CLAIM_001")

for claim in "${CLAIM_NUMBERS[@]}"; do
    echo "Testing claim: $claim"
    response=$(curl -s -w "%{http_code}" "$PDF_BASE/claim/$claim/preview")
    http_code="${response: -3}"
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Claim $claim preview successful"
    elif [ "$http_code" -eq 404 ]; then
        print_info "Claim $claim not found"
    else
        print_error "Claim $claim preview failed with status $http_code"
    fi
done

# Summary
print_header "Test Summary"
echo "Generated PDF files:"
ls -la test_*.pdf 2>/dev/null || echo "No PDF files generated"

echo ""
echo "Test completed!"
echo "Check the generated PDF files to verify they contain the expected content."
