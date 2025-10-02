import requests

# Test CORS with the backend
url = "http://localhost:5000/api/health"
headers = {
    "Origin": "http://localhost:3000",
    "Access-Control-Request-Method": "GET",
    "Access-Control-Request-Headers": "Content-Type"
}

try:
    # First, test a simple GET request
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.json()}")

    # Check if CORS headers are present
    cors_headers = ['Access-Control-Allow-Origin', 'Access-Control-Allow-Methods', 'Access-Control-Allow-Headers']
    for header in cors_headers:
        if header in response.headers:
            print(f"✓ {header}: {response.headers[header]}")
        else:
            print(f"✗ {header}: Missing")

except Exception as e:
    print(f"Error: {e}")
