#!/usr/bin/env python3
import requests
import json
import time

BASE_URL = "http://localhost:8000/api/auth"

print("Running Auth Flow Tests\n")

# Test 1: Register a new user
print("TEST 1: Register new user")
url = f"{BASE_URL}/register"
payload = {
    "email": "john@example.com",
    "password": "SecurePass123",
    "full_name": "John Doe"
}
resp = requests.post(url, json=payload)
print(f"  Status: {resp.status_code} - {'PASS' if resp.status_code == 201 else 'FAIL'}")

# Test 2: Try duplicate registration
print("\nTEST 2: Duplicate email registration")
payload = {
    "email": "john@example.com",
    "password": "AnotherPass123",
    "full_name": "Jane Doe"
}
resp = requests.post(url, json=payload)
print(f"  Status: {resp.status_code} - {'PASS' if resp.status_code == 400 else 'FAIL'}")
if resp.status_code == 400:
    print(f"  Error: {resp.json()['detail']}")

# Test 3: Valid login
print("\nTEST 3: Valid login")
url = f"{BASE_URL}/login"
payload = {
    "email": "john@example.com",
    "password": "SecurePass123",
    "remember_me": False
}
resp = requests.post(url, json=payload)
print(f"  Status: {resp.status_code} - {'PASS' if resp.status_code == 200 else 'FAIL'}")
if resp.status_code == 200:
    token = resp.json()['access_token']
    print(f"  Token: {token[:50]}...")

# Test 4: Invalid password
print("\nTEST 4: Invalid password login")
payload = {
    "email": "john@example.com",
    "password": "WrongPassword123",
    "remember_me": False
}
resp = requests.post(url, json=payload)
print(f"  Status: {resp.status_code} - {'PASS' if resp.status_code == 401 else 'FAIL'}")

# Test 5: Rate limiting (multiple failed attempts)
print("\nTEST 5: Rate limiting (5 failed attempts)")
for i in range(5):
    payload = {
        "email": "john@example.com",
        "password": f"Wrong{i}",
        "remember_me": False
    }
    resp = requests.post(url, json=payload)
    print(f"  Attempt {i+1}: {resp.status_code}")
    if resp.status_code == 429:
        print(f"  Rate limit triggered!")
        break

print("\nAll tests completed!")
