import time
from datetime import datetime

from network_utils import (CHECK_INTERVAL, EXCLUDED, get_device_ip,
                           get_dhcp_leases, load_devices, ping, send_email)


def find_unavailable_devices():
    """Ping every monitored device. Return a list of ones that do not reply."""
    leases = get_dhcp_leases()
    unavailable = []
    for device in load_devices():
        name = device["Device Name"]
        if name in EXCLUDED:
            continue
        ip = get_device_ip(device, leases)
        checked = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if ip is None:      # DHCP device with no lease
            print(f"{name:<9}{'no DHCP lease':<17}UNAVAILABLE")
            unavailable.append({"name": name, "ip": "No DHCP lease", "checked": checked})
        elif ping(ip):
            print(f"{name:<9}{ip:<17}UP")
        else:
            print(f"{name:<9}{ip:<17}UNAVAILABLE")
            unavailable.append({"name": name, "ip": ip, "checked": checked})
    return unavailable


def build_unavailable_email(device):
    """Fill in the Device Unavailable Notification template."""
    subject = f"Network Device Unavailable: {device['name']} ({device['ip']})"
    body = (
        "Dear Network Administrator,\n\n"
        "This is an automated notification that the following network device "
        "is currently unavailable:\n\n"
        f"Device Name: {device['name']}\n"
        f"IP Address: {device['ip']}\n"
        f"Last Checked: {device['checked']}\n\n"
        "Please investigate this issue at your earliest convenience.\n\n"
        "Best regards,\n"
        "Network Monitoring System\n"
    )
    return subject, body


def monitor():
    """Check devices every CHECK_INTERVAL seconds until stopped with Ctrl+C.

    An email is sent when a device becomes unavailable. A device that stays
    down is not emailed again until it comes back up and goes down again.
    """
    alerted = set()     # names of devices already reported as unavailable
    print(f"Continuous availability monitoring started "
          f"(every {CHECK_INTERVAL} seconds). Press Ctrl+C to stop.")
    try:
        while True:
            print(f"\nDevice Availability Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
            print(f"{'Name':<9}{'IP Address':<17}Status")
            print("-" * 38)
            try:
                unavailable = find_unavailable_devices()
            except Exception as error:      # e.g. router unreachable for DHCP leases
                print(f"Check failed ({error}). Retrying next cycle.")
                time.sleep(CHECK_INTERVAL)
                continue

            print()
            down_now = {device["name"] for device in unavailable}
            for name in alerted - down_now:
                print(f"{name} is available again.")
            alerted &= down_now

            for device in unavailable:
                if device["name"] in alerted:
                    continue        # already notified for this outage
                subject, body = build_unavailable_email(device)
                try:
                    send_email(subject, body)
                    alerted.add(device["name"])
                    print(f"Notification sent: {subject}")
                except Exception as error:
                    print(f"Could not send notification for {device['name']} ({error})")

            if not unavailable:
                print("All monitored devices are available.")
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nAvailability monitoring stopped.")


if __name__ == "__main__":
    monitor()