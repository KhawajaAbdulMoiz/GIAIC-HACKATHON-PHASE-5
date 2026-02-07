"""Test the backend server"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

print("Testing backend server...")

# Test root endpoint
response = client.get("/")
print(f"Root endpoint: {response.status_code} - {response.json()}")

# Test auth register
import uuid
test_email = f"test_{uuid.uuid4().hex[:8]}@test.com"
response = client.post("/api/v1/auth/register", json={
    "email": test_email,
    "password": "testpassword123"
})
print(f"Register: {response.status_code}")
if response.status_code == 200:
    print(f"  Response: {response.json()}")
else:
    print(f"  Error: {response.text}")

# Test login
response = client.post("/api/v1/auth/login", json={
    "email": test_email,
    "password": "testpassword123"
})
print(f"Login: {response.status_code}")
if response.status_code == 200:
    token = response.json().get("data", {}).get("token")
    print(f"  Token received: {token is not None}")
    
    # Test creating a task
    if token:
        response = client.post(
            "/api/v1/tasks",
            json={
                "title": "Test Task",
                "description": "Test Description",
                "priority": "high",
                "due_date": "2025-12-31T23:59:59",
                "recurrence_rule": '{"frequency": "weekly", "interval": 1}'
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"Create Task: {response.status_code}")
        if response.status_code == 200:
            print(f"  Task created: {response.json()}")
        else:
            print(f"  Error: {response.text}")
else:
    print(f"  Error: {response.text}")

print("\n[TEST COMPLETE]")
