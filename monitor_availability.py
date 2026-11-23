from datetime import datetime

from network_utils import (EXCLUDED, get_device_ip, get_dhcp_leases,
                           load_devices, ping, send_email)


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


if __name__ == "__main__":
    print(f"Device Availability Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    print(f"{'Name':<9}{'IP Address':<17}Status")
    print("-" * 38)
    unavailable = find_unavailable_devices()

    print()
    if not unavailable:
        print("All monitored devices are available. No notification sent.")
    for device in unavailable:
        subject, body = build_unavailable_email(device)
        try:
            send_email(subject, body)
            print(f"Notification sent: {subject}")
        except Exception as error:
            print(f"Could not send notification for {device['name']} ({error})")