#!/usr/bin/env python3
import requests
import json

# Test login with the user we just registered
url = "http://localhost:8000/api/auth/login"

payload = {
    "email": "testuser@example.com",
    "password": "SecurePass123",
    "remember_me": False
}

try:
    print(f"Testing login for: {payload['email']}")
    response = requests.post(url, json=payload, timeout=5)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Login successful!")
        print(f"Token: {data.get('access_token')[:50]}...")
        print(f"Token Type: {data.get('token_type')}")
    else:
        print(f"✗ Login failed: {response.status_code}")
        print(f"Response: {response.text}")

except Exception as e:
    print(f"✗ Request failed: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
