#!/bin/bash

# Test PDF generation with media data and Google Maps
# This script tests that PDFs contain all media data and Google Maps

BASE_URL="http://localhost:5000"
API_BASE="$BASE_URL/api"

echo "PDF Media Data & Google Maps Test"
echo "================================="
echo "Testing PDF generation with:"
echo "1. All captured images"
echo "2. All video recordings"
echo "3. Google Maps with patient location"
echo "4. Rich media data in table format"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Test 1: Check WebRTC Media Data
print_header "Testing WebRTC Media Data"
CLAIM_ID="123456654321"
echo "curl -X GET $API_BASE/webrtc/claims/$CLAIM_ID/media"
response=$(curl -s -w "\n%{http_code}" "$API_BASE/webrtc/claims/$CLAIM_ID/media")
http_code=$(echo "$response" | tail -n1)
response_body=$(echo "$response" | head -n -1)

if [ "$http_code" -eq 200 ]; then
    print_success "WebRTC API is working"
    # Extract counts using jq if available
    if command -v jq &> /dev/null; then
        images_count=$(echo "$response_body" | jq -r '.total_images // 0')
        recordings_count=$(echo "$response_body" | jq -r '.total_recordings // 0')
        has_location=$(echo "$response_body" | jq -r '.has_location // false')
        
        echo "   📸 Images: $images_count"
        echo "   🎥 Recordings: $recordings_count"
        echo "   📍 Has Location: $has_location"
        
        if [ "$has_location" = "true" ]; then
            lat=$(echo "$response_body" | jq -r '.location.patient_latitude // "N/A"')
            lng=$(echo "$response_body" | jq -r '.location.patient_longitude // "N/A"')
            address=$(echo "$response_body" | jq -r '.location.patient_address // "N/A"')
            echo "   🗺️  Location: $lat, $lng"
            echo "   📍 Address: $address"
        fi
    else
        echo "   (Install jq for detailed parsing)"
    fi
else
    print_error "WebRTC API failed with status $http_code"
fi

# Test 2: Check Google Maps API
print_header "Testing Google Maps API"
API_KEY="AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI"
LAT="27.17796664"
LNG="75.71930921"

echo "Testing Google Maps API with coordinates: $LAT, $LNG"
map_url="https://maps.googleapis.com/maps/api/staticmap?center=$LAT,$LNG&zoom=16&size=400x250&markers=color:red%7C$LAT,$LNG&key=$API_KEY"

map_response=$(curl -s -w "%{http_code}" "$map_url" -o "test_map.png")
map_http_code="$map_response"

if [ "$map_http_code" -eq 200 ]; then
    if [ -f "test_map.png" ]; then
        map_size=$(stat -f%z "test_map.png" 2>/dev/null || stat -c%s "test_map.png" 2>/dev/null)
        print_success "Google Maps API working"
        echo "   🗺️  Map image size: $map_size bytes"
        echo "   📍 Coordinates: $LAT, $LNG"
        echo "   💾 Map saved as: test_map.png"
    else
        print_error "Map image file was not created"
    fi
else
    print_error "Google Maps API failed with status $map_http_code"
fi

# Test 3: Test Claim Preview
print_header "Testing Claim Preview"
CLAIM_NUMBER="123456789"
echo "curl -X GET $API_BASE/claims/$CLAIM_NUMBER/preview"
response=$(curl -s -w "\n%{http_code}" "$API_BASE/claims/$CLAIM_NUMBER/preview")
http_code=$(echo "$response" | tail -n1)
response_body=$(echo "$response" | head -n -1)

if [ "$http_code" -eq 200 ]; then
    print_success "Claim preview working"
    if command -v jq &> /dev/null; then
        images_count=$(echo "$response_body" | jq -r '.media_summary.images_count // 0')
        recordings_count=$(echo "$response_body" | jq -r '.media_summary.recordings_count // 0')
        has_location=$(echo "$response_body" | jq -r '.location != null')
        
        echo "   📊 Media Summary:"
        echo "     - Images: $images_count"
        echo "     - Recordings: $recordings_count"
        
        if [ "$has_location" = "true" ]; then
            lat=$(echo "$response_body" | jq -r '.location.patient_latitude // "N/A"')
            lng=$(echo "$response_body" | jq -r '.location.patient_longitude // "N/A"')
            echo "   📍 Location: $lat, $lng"
        fi
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found"
else
    print_error "Claim preview failed with status $http_code"
fi

# Test 4: Generate PDF
print_header "Testing PDF Generation"
echo "curl -X GET $API_BASE/claims/$CLAIM_NUMBER/pdf -o media_maps_report.pdf"
response=$(curl -s -w "%{http_code}" "$API_BASE/claims/$CLAIM_NUMBER/pdf" -o "media_maps_report.pdf")
http_code="$response"

if [ "$http_code" -eq 200 ]; then
    if [ -f "media_maps_report.pdf" ]; then
        pdf_size=$(stat -f%z "media_maps_report.pdf" 2>/dev/null || stat -c%s "media_maps_report.pdf" 2>/dev/null)
        print_success "PDF generated successfully"
        echo "   📄 PDF Size: $pdf_size bytes"
        echo "   💾 PDF saved as: media_maps_report.pdf"
        
        # Check if PDF is substantial
        if [ "$pdf_size" -gt 100000 ]; then
            echo "   ✅ PDF appears to contain rich content (images/maps)"
        else
            echo "   ⚠️  PDF seems small - may not contain all media data"
        fi
    else
        print_error "PDF file was not created"
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found"
else
    print_error "PDF generation failed with status $http_code"
fi

# Test 5: Test PDF Service Directly
print_header "Testing PDF Service Directly"
echo "curl -X GET $API_BASE/pdf/claim/$CLAIM_NUMBER/report -o pdf_service_report.pdf"
response=$(curl -s -w "%{http_code}" "$API_BASE/pdf/claim/$CLAIM_NUMBER/report" -o "pdf_service_report.pdf")
http_code="$response"

if [ "$http_code" -eq 200 ]; then
    if [ -f "pdf_service_report.pdf" ]; then
        pdf_size=$(stat -f%z "pdf_service_report.pdf" 2>/dev/null || stat -c%s "pdf_service_report.pdf" 2>/dev/null)
        print_success "PDF service working"
        echo "   📄 PDF Size: $pdf_size bytes"
        echo "   💾 PDF saved as: pdf_service_report.pdf"
    else
        print_error "PDF service file was not created"
    fi
elif [ "$http_code" -eq 404 ]; then
    print_info "Claim $CLAIM_NUMBER not found"
else
    print_error "PDF service failed with status $http_code"
fi

# Summary
print_header "Test Summary"
echo "Generated files:"
ls -la *.pdf *.png 2>/dev/null || echo "No files generated"

echo ""
echo "Test completed!"
echo ""
echo "Expected PDF content:"
echo "✅ All captured images with previews"
echo "✅ All video recordings with metadata"
echo "✅ Google Maps showing patient location"
echo "✅ Professional table formatting"
echo "✅ Rich media data from WebRTC API"
echo ""
echo "Check the generated PDF files to verify they contain:"
echo "- 📸 Image previews and details"
echo "- 🎥 Recording information and URLs"
echo "- 🗺️  Google Maps with patient coordinates"
echo "- 📊 Well-formatted tables with all data"

