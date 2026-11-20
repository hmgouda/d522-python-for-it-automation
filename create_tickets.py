import requests
from datetime import datetime

from check_devices import check_device, get_dhcp_leases
from read_devices import load_devices

API_URL = "http://10.10.10.200:5000"
API_TOKEN = "REDACTED_API_TOKEN"
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}
ISSUE_TYPE = "Rogue DNS configuration"

def check_api():
    """Confirm the helpdesk web service is reachable."""
    response = requests.get(f"{API_URL}/api/health", timeout=5)
    print(f"Connecting to {API_URL} ... {response.status_code} {response.json()}")
    return response.status_code == 200


def create_ticket(name, ip, ping_status, dns_status):
    """Create one helpdesk ticket for an affected device"""
    ticket = {
        "title": f"{ISSUE_TYPE} - {name} ({ip})",
        "description": (
            f"Issue type: {ISSUE_TYPE}\n"
            f"Device: {name}\n"
            f"IP address: {ip}\n"
            f"Ping Status: {ping_status}\n"
            f"Device Status: {dns_status}\n"
            f"Detected: {datetime.now():%Y-%m-%d %H:%M:%S}"
        ),
        "priority": "high",
        "status": "open",
        "requester_email": "monitoring@d522.wgu.internal",
    }
    return requests.post(f"{API_URL}/api/tickets", json=ticket,
                         headers=HEADERS, timeout=5)


if __name__ == "__main__":
    print(f"Helpdesk Ticket Creation - {datetime.now():%Y-%m-%d %H:%M:%S}\n")

    if not check_api():
        print("Helpdesk API is not reachable. No tickets created.")
    else:
        print("Scanning devices...\n")
        leases = get_dhcp_leases()
        created = 0
        for device in load_devices():
            ip, ping_status, dns_status = check_device(device, leases)
            if dns_status.startswith("COMPROMISED"):
                response = create_ticket(device["Device Name"], ip,
                                         ping_status, dns_status)
                result = response.json()
                print(f"[{response.status_code}] Ticket #{result['id']} - "
                      f"{result['title']} | status: {result['status']} | "
                      f"priority: {result['priority']}")
                created += 1
        print(f"\nTickets created: {created}")