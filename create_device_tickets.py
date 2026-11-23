from monitor_availability import find_unavailable_devices
from network_utils import create_ticket

for device in find_unavailable_devices():
    ticket = create_ticket(f"Device Unavailable - {device['name']}", "Device did not respond to ping.")
    print(ticket)