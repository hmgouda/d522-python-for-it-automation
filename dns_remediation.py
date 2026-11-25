import time
from datetime import datetime

from network_utils import (CHECK_INTERVAL, EXCLUDED, VALID_DNS, DEVICE_USER, DEVICE_PASS,
                           load_devices, get_dhcp_leases, get_device_ip,
                           get_dns_servers, ssh_run, send_email,
                           create_ticket, update_ticket)

EXPECTED_DNS = ["10.10.10.10", "10.10.10.20"]
FIX_COMMAND = ("echo 'nameserver 10.10.10.10' | sudo tee /etc/resolv.conf && "
               "echo 'nameserver 10.10.10.20' | sudo tee -a /etc/resolv.conf")


def check_dns_settings():
    """SSH into each Ubuntu device and compare its DNS servers to the approved list."""
    leases = get_dhcp_leases()
    results = []
    for device in load_devices():
        name = device["Device Name"]
        if name in EXCLUDED or device["OS"] != "Ubuntu":
            continue
        ip = get_device_ip(device, leases)
        if ip is None:      # DHCP device with no lease
            print(f"Skipping {name}: no DHCP lease found.")
            continue
        try:
            servers = get_dns_servers(ip)
        except Exception as error:      # device down or SSH refused
            print(f"Skipping {name} ({ip}): could not read DNS settings ({error}).")
            continue
        bad = [s for s in servers if s not in VALID_DNS]
        results.append({
            "name": name,
            "ip": ip,
            "servers": servers,
            "bad": bad,
            "checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
    return results


def print_table(results):
    """Print one row per device with its DNS servers and status."""
    print(f"{'Name':<8} {'IP Address':<16} {'DNS Servers':<36} Status")
    print("-" * 70)
    for r in results:
        status = "ALTERED" if r["bad"] else "OK"
        print(f"{r['name']:<8} {r['ip']:<16} {', '.join(r['servers']):<36} {status}")


def build_dns_alert_email(r):
    """Fill in the DNS Setting Altered Notification template."""
    subject = f"DNS Configuration Alert: {r['name']} ({r['ip']})"
    body = (
        "Dear Network Administrator,\n\n"
        "This is an automated alert that the DNS configuration for the following "
        "device has been altered from the expected settings:\n\n"
        f"Device Name: {r['name']}\n"
        f"IP Address: {r['ip']}\n"
        f"Detected DNS Setting: {', '.join(r['servers'])}\n"
        f"Expected DNS Setting: {', '.join(EXPECTED_DNS)}\n"
        f"Time Detected: {r['checked']}\n\n"
        "The system will attempt to automatically correct this configuration.\n\n"
        "Best regards,\n"
        "Network Monitoring System"
    )
    return subject, body


def fix_dns(ip):
    """Rewrite /etc/resolv.conf with the approved DNS servers, then re-read it."""
    ssh_run(ip, DEVICE_USER, DEVICE_PASS, FIX_COMMAND)
    return get_dns_servers(ip)


def remediate(r):
    """Alert, open a ticket, fix the DNS setting, and resolve the ticket."""
    subject, body = build_dns_alert_email(r)
    send_email(subject, body)
    print(f"  Alert email sent: {subject}")

    description = (
        f"Issue type: DNS Setting Altered\n"
        f"Device: {r['name']}\n"
        f"IP address: {r['ip']}\n"
        f"Detected DNS: {', '.join(r['servers'])}\n"
        f"Expected DNS: {', '.join(EXPECTED_DNS)}\n"
        f"Time detected: {r['checked']}"
    )
    ticket = create_ticket(f"DNS Setting Altered: {r['name']} ({r['ip']})", description)
    print(f"  Ticket #{ticket['id']} created | {ticket['status']}")

    new_servers = fix_dns(r["ip"])
    if new_servers and all(s in VALID_DNS for s in new_servers):
        print(f"  DNS corrected to: {', '.join(new_servers)}")
        updated = update_ticket(ticket["id"], {"status": "resolved"})
        print(f"  Ticket #{ticket['id']} updated | {updated['status']}")
    else:
        print(f"  Fix failed, DNS is still: {', '.join(new_servers)}. Ticket left open.")


def run_check():
    """Run one DNS check and remediate any device whose DNS was altered."""
    print(f"\nDNS Configuration Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    results = check_dns_settings()
    print_table(results)

    altered = [r for r in results if r["bad"]]
    if not altered:
        print("\nAll DNS settings are correct. No action needed.")
        return

    print(f"\n{len(altered)} device(s) with altered DNS. Starting remediation...")
    for r in altered:
        print(f"\n{r['name']} ({r['ip']})")
        try:
            remediate(r)
        except Exception as e:
            print(f"  Error during remediation: {e}")

    print(f"\nDNS Configuration After Remediation - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    print_table(check_dns_settings())


def monitor():
    """Check DNS settings every CHECK_INTERVAL seconds until stopped with Ctrl+C."""
    print(f"Continuous DNS monitoring started "
          f"(every {CHECK_INTERVAL} seconds). Press Ctrl+C to stop.")
    try:
        while True:
            try:
                run_check()
            except Exception as error:      # e.g. router unreachable for DHCP leases
                print(f"Check failed ({error}). Retrying next cycle.")
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nDNS monitoring stopped.")


if __name__ == "__main__":
    monitor()