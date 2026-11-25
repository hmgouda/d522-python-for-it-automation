import time
from datetime import datetime

from monitor_availability import find_unavailable_devices
from network_utils import CHECK_INTERVAL, create_ticket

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


def monitor():
    """Check devices every CHECK_INTERVAL seconds until stopped with Ctrl+C.

    A ticket is created when a device becomes unavailable. A device that stays
    down keeps its one ticket instead of getting a new one every cycle.
    """
    open_tickets = {}   # device name -> ticket id for the current outage
    print(f"Continuous ticket monitoring started "
          f"(every {CHECK_INTERVAL} seconds). Press Ctrl+C to stop.")
    try:
        while True:
            print(f"\nHelpdesk Ticket Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
            try:
                unavailable = find_unavailable_devices()
            except Exception as error:      # e.g. router unreachable for DHCP leases
                print(f"Check failed ({error}). Retrying next cycle.")
                time.sleep(CHECK_INTERVAL)
                continue

            print()
            down_now = {device["name"] for device in unavailable}
            for name in list(open_tickets):
                if name not in down_now:
                    print(f"{name} is available again (ticket #{open_tickets.pop(name)}).")

            for device in unavailable:
                if device["name"] in open_tickets:
                    continue        # ticket already open for this outage
                title, description = build_ticket(device)
                try:
                    ticket = create_ticket(title, description)
                    open_tickets[device["name"]] = ticket["id"]
                    print(f"Ticket #{ticket['id']} created: {ticket['title']} "
                          f"| status: {ticket['status']} | priority: {ticket['priority']}")
                except Exception as error:
                    print(f"Could not create ticket for {device['name']} ({error})")

            if not unavailable:
                print("All monitored devices are available. No tickets needed.")
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nTicket monitoring stopped.")


if __name__ == "__main__":
    monitor()