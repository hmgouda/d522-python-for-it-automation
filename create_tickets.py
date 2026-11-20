import requests

API_URL = "http://10.10.10.200:5000"
API_TOKEN = "REDACTED_API_TOKEN"
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}

# 1. Check that the web service is reachable
health = requests.get(f"{API_URL}/api/health", timeout=5)
print(f"Health check: {health.status_code} {health.json()}")

# 2. Create one test ticket
ticket = {
    "title": "Test ticket from create_tickets.py",
    "description": "Testing connection to the helpdesk API.",
    "priority": "low",
    "status": "open",
}
response = requests.post(f"{API_URL}/api/tickets", json=ticket,
                         headers=HEADERS, timeout=5)
print(f"Create ticket: {response.status_code}")
print(response.json())