from datetime import datetime

import requests

from alert_email import send_email
from check_devices import check_device, get_dhcp_leases
from create_tickets import API_URL, HEADERS, ISSUE_TYPE
from read_devices import load_devices

SUBJECT = "RESOLVED: DNS Service Issue and Device Compromise-All Issues Remediated"


def get_open_dns_tickets():
    """Return the open helpdesk tickets created for the rogue DNS issue."""
    response = requests.get(f"{API_URL}/api/tickets", headers=HEADERS,
                            params={"status": "open"}, timeout=5)
    print(f"Helpdesk API: {response.status_code} - read open tickets")
    return[t for t in response.json()
           if t["title"].startswith(f"{ISSUE_TYPE} - ")]


def get_affected_devices(tickets):
    """Build {device name: ip} from ticket titles like 'Rogue DNS configuration - PC2 (192.168.20.101)'."""
    devices = {}
    for ticket in tickets:
        name_and_ip = ticket["title"].split(" - ", 1)[1]
        name, ip = name_and_ip.split(" (")
        devices[name] = ip.rstrip(")")
    return dict(sorted(devices.items()))


def verify_devices(devices):
    """Re-check each affected device. Return True only if all are clean."""
    leases = get_dhcp_leases()
    all_clean = True
    for device in load_devices():
        if device["Device Name"] in devices:
            ip, ping_status, dns_status = check_device(device, leases)
            print(f"  {device['Device Name']:<6} {ip:<16} {dns_status}")
            if not dns_status.startswith("OK"):
                all_clean = False
    return all_clean


def build_resolution_body(devices):
    """Fill in the resolution Notification email template."""
    device_list = "\n".join(f"Device Name: {name} | IP Address: {ip}"
                            for name, ip in devices.items())
    return(
        "Dear Stakeholders,\n\n"
        "This is an automated notification to inform you that the DNS service "
        "issue and all related device compromises have been successfully "
        "resolved. The following devices were affected and have now been "
        "remediated:\n\n"
        f"{device_list}\n\n"
        "No further action is required at this time. If you have any questions "
        "or concerns, please contact the IT support team.\n\n"
        "Thank you for your attention.\n\n"
        "Best regards,\n"
        "Network Monitoring System\n"
    )


def resolve_ticket(ticket_id):
    """Mark one helpdesk ticket as resolved."""
    response = requests.patch(f"{API_URL}/api/tickets/{ticket_id}",
                              json={"status": "resolved"},
                              headers=HEADERS, timeout=5)
    return response.status_code, response.json().get("status")


if __name__ == "__main__":
    print(f"Resolution Notification - {datetime.now():%Y-%m-%d %H:%M:%S}\n")

    tickets = get_open_dns_tickets()
    devices = get_affected_devices(tickets)
    if not devices:
        print("No open rogue DNS tickets found. No email sent.")
    else:
        print(f"\nVerifying {len(devices)} affected devices are remediated:")
        if not verify_devices(devices):
            print("\nOne or more devices are still compromised. No email sent.")
        else:
            send_email(SUBJECT, build_resolution_body(devices))
            print("\nResolution email sent. Affected devices reported:")
            for name, ip in devices.items():
                print(f"  - {name} ({ip})")

            print("\nClosing helpdesk tickets:")
            for ticket in tickets:
                code, status = resolve_ticket(ticket["id"])
                print(f"  [{code}] Ticket #{ticket['id']} -> {status}")
