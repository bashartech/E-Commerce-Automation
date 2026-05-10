import requests
import json

# Test the complete chatbot workflow

BASE_URL = "http://localhost:8001"

print("=" * 60)
print("TESTING AI CHATBOT WORKFLOW")
print("=" * 60)

# Step 1: Test login
print("\n1. Testing login...")
login_data = {
    "email": "test@example.com",
    "password": "password123"
}

try:
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    if response.status_code == 200:
        data = response.json()
        token = data.get("access_token")
        user = data.get("user")
        print(f"   SUCCESS: Logged in as {user['email']}")
        print(f"   Token: {token[:50]}...")
    else:
        print(f"   FAILED: {response.status_code} - {response.text}")
        exit(1)
except Exception as e:
    print(f"   ERROR: {e}")
    print("   Make sure backend is running on port 8001")
    exit(1)

# Step 2: Test chatbot status
print("\n2. Testing chatbot status...")
headers = {"Authorization": f"Bearer {token}"}

try:
    response = requests.get(f"{BASE_URL}/api/chatbot/status", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"   SUCCESS: Chatbot is available")
        print(f"   Capabilities: {', '.join(data['capabilities'])}")
    else:
        print(f"   FAILED: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ERROR: {e}")

# Step 3: Test chatbot chat
print("\n3. Testing chatbot chat...")
chat_data = {"message": "Show me products"}

try:
    response = requests.post(
        f"{BASE_URL}/api/chatbot/chat",
        json=chat_data,
        headers=headers
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   SUCCESS: Got response from chatbot")
        print(f"   Response: {data['response'][:200]}...")
    else:
        print(f"   FAILED: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
print("\nIf all tests passed, the chatbot is working!")
print("Now login at http://localhost:3000/login and try the chatbot.")
