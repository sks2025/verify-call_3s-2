#!/usr/bin/env python3
"""
Test script to upload a file to S3 and verify it works
"""

import os
import sys
from pathlib import Path
from io import BytesIO

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.services.s3 import upload_file_to_s3, upload_fileobj_to_s3, s3_key_for_recording, generate_s3_url, check_s3_object_exists
from app.core.config import settings

def test_upload_file():
    """Test uploading a file to S3"""
    print("Testing file upload to S3...")

    # Use the test_upload.txt file
    test_file_path = Path(__file__).parent / ".." / "test_upload.txt"
    if not test_file_path.exists():
        print(f"❌ Test file not found: {test_file_path}")
        return False

    try:
        # Generate S3 key
        s3_key = s3_key_for_recording("test_upload.txt")

        # Upload file
        s3_url = upload_file_to_s3(str(test_file_path), s3_key, "text/plain")

        print(f"✅ File uploaded successfully!")
        print(f"   S3 Key: {s3_key}")
        print(f"   S3 URL: {s3_url}")

        # Check if object exists
        exists = check_s3_object_exists(s3_key)
        if exists:
            print("✅ Object exists in S3")
        else:
            print("❌ Object does not exist in S3")

        return True

    except Exception as e:
        print(f"❌ Error uploading file: {e}")
        return False

def test_upload_fileobj():
    """Test uploading a file object to S3"""
    print("\nTesting file object upload to S3...")

    try:
        # Create a test file object
        test_content = b"Hello, this is a test file for S3 upload!"
        file_obj = BytesIO(test_content)

        # Generate S3 key
        s3_key = s3_key_for_recording("test_fileobj.txt")

        # Upload file object
        s3_url = upload_fileobj_to_s3(file_obj, s3_key, "text/plain")

        print(f"✅ File object uploaded successfully!")
        print(f"   S3 Key: {s3_key}")
        print(f"   S3 URL: {s3_url}")

        # Check if object exists
        exists = check_s3_object_exists(s3_key)
        if exists:
            print("✅ Object exists in S3")
        else:
            print("❌ Object does not exist in S3")

        return True

    except Exception as e:
        print(f"❌ Error uploading file object: {e}")
        return False

def test_invalid_credentials():
    """Test with invalid credentials to check error handling"""
    print("\nTesting error handling with invalid credentials...")

    # Temporarily modify settings
    original_key = settings.AWS_ACCESS_KEY_ID
    original_secret = settings.AWS_SECRET_ACCESS_KEY

    try:
        # Set invalid credentials
        settings.AWS_ACCESS_KEY_ID = "invalid_key"
        settings.AWS_SECRET_ACCESS_KEY = "invalid_secret"

        # Try to upload
        test_file_path = Path(__file__).parent / ".." / "test_upload.txt"
        if test_file_path.exists():
            s3_key = s3_key_for_recording("test_error.txt")
            try:
                upload_file_to_s3(str(test_file_path), s3_key, "text/plain")
                print("❌ Expected error but upload succeeded with invalid credentials")
                return False
            except Exception as e:
                print(f"✅ Correctly caught error with invalid credentials: {e}")
                return True
        else:
            print("❌ Test file not found for error testing")
            return False

    finally:
        # Restore original credentials
        settings.AWS_ACCESS_KEY_ID = original_key
        settings.AWS_SECRET_ACCESS_KEY = original_secret

if __name__ == "__main__":
    print("S3 Upload Test Script")
    print("=" * 40)

    # Check if AWS credentials are configured
    if not all([settings.AWS_ACCESS_KEY_ID, settings.AWS_SECRET_ACCESS_KEY, settings.AWS_REGION, settings.S3_BUCKET]):
        print("❌ AWS credentials not fully configured")
        sys.exit(1)

    print("✅ AWS credentials configured")
    print(f"AWS Region: {settings.AWS_REGION}")
    print(f"S3 Bucket: {settings.S3_BUCKET}")

    # Test file upload
    success1 = test_upload_file()

    # Test file object upload
    success2 = test_upload_fileobj()

    # Test error handling
    success3 = test_invalid_credentials()

    print("\n" + "=" * 40)
    if success1 and success2 and success3:
        print("🎉 All S3 upload tests passed!")
    else:
        print("❌ Some S3 upload tests failed!")
        print("Please check the errors above and fix any issues.")
