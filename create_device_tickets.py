from datetime import datetime

from monitor_availability import find_unavailable_devices
from network_utils import create_ticket

ISSUE_TYPE = "Device Unavailable"


def build_ticket(device):
    """Return the title and description for one unavailable device."""
    title = f"{ISSUE_TYPE}: {device['name']} ({device['ip']})"
    description = (
        f"Issue type: {ISSUE_TYPE} (no response to ping)\n"
        f"Device: {device['name']}\n"
        f"IP address: {device['ip']}\n"
        f"Last checked: {device['checked']}"
    )
    return title, description


if __name__ == "__main__":
    print(f"Helpdesk Ticket Creation - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    unavailable = find_unavailable_devices()
    print()

    if not unavailable:
        print("All monitored devices are available. No tickets created.")
    for device in unavailable:
        title, description = build_ticket(device)
        try:
            ticket = create_ticket(title, description)
            print(f"Ticket #{ticket['id']} created: {ticket['title']} "
                f"| status: {ticket['status']} | priority: {ticket['priority']}")
        except Exception as error:
            print(f"Could not create ticket for {device['name']} ({error})")