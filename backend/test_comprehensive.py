#!/usr/bin/env python3
import requests
import json
import time

BASE_URL = "http://localhost:8000/api/auth"

def test_invalid_login():
    """Test login with wrong password"""
    print("\n=== Testing Invalid Login ===")
    url = f"{BASE_URL}/login"
    payload = {
        "email": "testuser@example.com",
        "password": "WrongPassword123",
        "remember_me": False
    }
    
    response = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 401:
        print(f"[PASS] Correctly rejected invalid password")
        print(f"Response: {response.json()}")
    else:
        print(f"[FAIL] Expected 401, got {response.status_code}")

def test_nonexistent_user():
    """Test login with non-existent user"""
    print("\n=== Testing Non-existent User ===")
    url = f"{BASE_URL}/login"
    payload = {
        "email": "nonexistent@example.com",
        "password": "SomePassword123",
        "remember_me": False
    }
    
    response = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 401:
        print(f"✓ Correctly rejected non-existent user")
        print(f"Response: {response.json()}")
    else:
        print(f"[FAIL] Expected 401, got {response.status_code}")

def test_duplicate_email_registration():
    """Test registering with duplicate email"""
    print("\n=== Testing Duplicate Email Registration ===")
    url = f"{BASE_URL}/register"
    payload = {
        "email": "testuser@example.com",
        "password": "AnotherPass123",
        "full_name": "Another User"
    }
    
    response = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 400:
        print(f"[PASS] Correctly rejected duplicate email")
        print(f"Response: {response.json()}")
    else:
        print(f"[FAIL] Expected 400, got {response.status_code}")

def test_invalid_password_format():
    """Test registration with weak password"""
    print("\n=== Testing Weak Password ===")
    url = f"{BASE_URL}/register"
    payload = {
        "email": "newuser@example.com",
        "password": "short",  # Too short, no digits
        "full_name": "New User"
    }
    
    response = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 422:
        print(f"[PASS] Correctly rejected weak password")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text}")
    else:
        print(f"[FAIL] Expected 422, got {response.status_code}")
        print(f"Response: {response.text}")

def test_rate_limiting():
    """Test rate limiting after multiple failed attempts"""
    print("\n=== Testing Rate Limiting ===")
    url = f"{BASE_URL}/login"
    
    # Try 5+ failed logins
    for i in range(6):
        payload = {
            "email": "testuser@example.com",
            "password": f"WrongPass{i}",
            "remember_me": False
        }
        
        response = requests.post(url, json=payload, timeout=5)
        print(f"Attempt {i+1}: Status {response.status_code}")
        
        if response.status_code == 429:
            print(f"[PASS] Rate limiting activated after {i+1} attempts")
            print(f"Response: {response.json()}")
            break
    else:
        print(f"[FAIL] Rate limiting should have been activated")

if __name__ == "__main__":
    print("Running comprehensive login/registration tests...")
    
    try:
        test_invalid_login()
        test_nonexistent_user()
        test_duplicate_email_registration()
        test_invalid_password_format()
        test_rate_limiting()
        
        print("\n=== All tests completed ===")
    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
