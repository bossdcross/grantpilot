#!/usr/bin/env python3

import requests
import subprocess
import time

# Setup test user for NPI testing
timestamp = int(time.time())
user_id = f"test_user_{timestamp}"
session_token = f"test_session_{timestamp}"
email = f"test.npi.{timestamp}@example.com"

# Create test user in MongoDB
mongo_command = f"""
mongosh --eval "
use('test_database');
db.users.insertOne({{
  user_id: '{user_id}',
  email: '{email}',
  name: 'NPI Test User',
  picture: 'https://via.placeholder.com/150',
  created_at: new Date()
}});
db.user_sessions.insertOne({{
  user_id: '{user_id}',
  session_token: '{session_token}',
  expires_at: new Date(Date.now() + 7*24*60*60*1000),
  created_at: new Date()
}});
print('Test user created for NPI testing');
"
"""

result = subprocess.run(mongo_command, shell=True, capture_output=True, text=True)
if result.returncode != 0:
    print("Failed to create test user")
    exit(1)

print(f"✅ Created test user: {user_id}")
print(f"✅ Session token: {session_token}")

# Test NPI validation
base_url = "https://irb-protocol-builder.preview.emergentagent.com"
headers = {'Authorization': f'Bearer {session_token}'}

print("\n🔍 Testing NPI Validation...")

# Test 1: Valid format NPI (but won't be in real NPPES)
print("Testing NPI: 1234567890")
response = requests.get(f"{base_url}/api/npi/validate/1234567890", headers=headers, timeout=30)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    result = response.json()
    print(f"Valid: {result.get('valid')}")
    print(f"Error: {result.get('error')}")
    if result.get('provider_name'):
        print(f"Provider: {result.get('provider_name')}")

# Test 2: Invalid format NPI
print("\nTesting invalid NPI: 123")
response = requests.get(f"{base_url}/api/npi/validate/123", headers=headers, timeout=30)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    result = response.json()
    print(f"Valid: {result.get('valid')}")
    print(f"Error: {result.get('error')}")

# Test 3: Try a potentially real NPI (if it exists)
print("\nTesting potential real NPI: 1982621879")
response = requests.get(f"{base_url}/api/npi/validate/1982621879", headers=headers, timeout=30)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    result = response.json()
    print(f"Valid: {result.get('valid')}")
    if result.get('valid'):
        print(f"Provider: {result.get('provider_name')}")
        print(f"Specialty: {result.get('specialty')}")
        print(f"Address: {result.get('address')}")
    else:
        print(f"Error: {result.get('error')}")

# Cleanup
cleanup_command = f"""
mongosh --eval "
use('test_database');
db.users.deleteOne({{user_id: '{user_id}'}});
db.user_sessions.deleteOne({{session_token: '{session_token}'}});
print('Cleanup completed');
"
"""

subprocess.run(cleanup_command, shell=True, capture_output=True)
print("\n✅ Cleanup completed")