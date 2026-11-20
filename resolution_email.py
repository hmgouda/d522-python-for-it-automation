import json

import requests

from create_tickets import API_URL, HEADERS

response = requests.get(f"{API_URL}/api/tickets", headers=HEADERS,
                        params={"status": "open"}, timeout=5)
print(f"Get open tickets: {response.status_code}")
print(json.dumps(response.json(), indent=2)[:2000])