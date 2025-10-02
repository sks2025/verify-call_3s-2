#!/usr/bin/env python3
"""
Script to check S3 bucket policy and CORS configuration
"""

import os
import sys
import json
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.services.s3 import get_s3
from app.core.config import settings

def check_bucket_policy():
    """Check the bucket policy"""
    try:
        s3_client = get_s3()
        bucket_name = settings.S3_BUCKET

        try:
            response = s3_client.get_bucket_policy(Bucket=bucket_name)
            policy = json.loads(response['Policy'])
            print(f"✅ Bucket policy found for '{bucket_name}':")
            print(json.dumps(policy, indent=2))
            return policy
        except s3_client.exceptions.NoSuchBucketPolicy:
            print(f"❌ No bucket policy set for '{bucket_name}'")
            return None
        except Exception as e:
            print(f"❌ Error getting bucket policy: {e}")
            return None

    except Exception as e:
        print(f"❌ Error checking bucket policy: {e}")
        return None

def check_bucket_cors():
    """Check the bucket CORS configuration"""
    try:
        s3_client = get_s3()
        bucket_name = settings.S3_BUCKET

        try:
            response = s3_client.get_bucket_cors(Bucket=bucket_name)
            cors = response['CORSRules']
            print(f"✅ CORS configuration found for '{bucket_name}':")
            print(json.dumps(cors, indent=2))
            return cors
        except s3_client.exceptions.NoSuchCORSConfiguration:
            print(f"❌ No CORS configuration set for '{bucket_name}'")
            return None
        except Exception as e:
            print(f"❌ Error getting CORS configuration: {e}")
            return None

    except Exception as e:
        print(f"❌ Error checking CORS: {e}")
        return None

def set_bucket_cors():
    """Set CORS configuration for the bucket"""
    try:
        s3_client = get_s3()
        bucket_name = settings.S3_BUCKET

        cors_configuration = {
            'CORSRules': [
                {
                    'AllowedHeaders': ['*'],
                    'AllowedMethods': ['GET', 'PUT', 'POST', 'DELETE', 'HEAD'],
                    'AllowedOrigins': ['*'],
                    'ExposeHeaders': []
                }
            ]
        }

        s3_client.put_bucket_cors(Bucket=bucket_name, CORSConfiguration=cors_configuration)
        print(f"✅ CORS configuration set for '{bucket_name}'")
        return True

    except Exception as e:
        print(f"❌ Error setting CORS: {e}")
        return False

if __name__ == "__main__":
    print("S3 Bucket Policy and CORS Check Script")
    print("=" * 50)

    # Check if AWS credentials are configured
    if not all([settings.AWS_ACCESS_KEY_ID, settings.AWS_SECRET_ACCESS_KEY, settings.AWS_REGION, settings.S3_BUCKET]):
        print("❌ AWS credentials not fully configured")
        sys.exit(1)

    print("✅ AWS credentials configured")
    print(f"AWS Region: {settings.AWS_REGION}")
    print(f"S3 Bucket: {settings.S3_BUCKET}")

    # Check bucket policy
    print("\n--- Checking Bucket Policy ---")
    policy = check_bucket_policy()

    # Check CORS
    print("\n--- Checking CORS Configuration ---")
    cors = check_bucket_cors()

    # If no CORS, offer to set it
    if cors is None:
        print("\n--- Setting CORS Configuration ---")
        set_cors = input("No CORS configuration found. Set default CORS? (y/n): ").lower().strip()
        if set_cors == 'y':
            set_bucket_cors()
        else:
            print("Skipping CORS setup. You can set it manually in AWS Console.")

    print("\n🎉 Bucket policy and CORS check completed!")
