import sys
from datetime import datetime

from check_devices import ssh_run, check_device, get_dhcp_leases, get_dns_servers
from read_devices import load_devices

CORRECT_DNS = ["10.10.10.10", "10.10.10.20"]
TEST_NAME = "ns1.d522.wgu.internal"


def find_affected_devices(only=None):
    """Return (device, ip) for each compromised device, or just the one named."""
    leases = get_dhcp_leases()
    affected = []
    for device in load_devices():
        if only and device["Device Name"].upper() != only.upper():
            continue
        ip, ping_status, dns_status = check_device(device, leases)
        if dns_status.startswith("COMPROMISED"):
            affected.append((device,ip))
    return affected


def fix_dns(device, ip):
    """Overwrite /etc/resolv.conf with the correct internal DNS servers."""
    lines = "".join(f"nameserver {server}\\n" for server in CORRECT_DNS)
    command = f"printf '{lines}' | sudo -n tee /etc/resolv.conf > /dev/null"
    ssh_run(ip, device["Username"], device["Password"], command)


def test_lookup(device, ip):
    """Ask the device to resolve a name using its new DNS settings."""
    return ssh_run(ip, device["Username"], device["Password"],
                   f"getent hosts {TEST_NAME}").strip()


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    print(f"DNS Settings Remediation - {datetime.now():%Y-%m-%d %H:%M:%S}\n")

    affected = find_affected_devices(only)
    if not affected:
        print("No compromised devices found. Nothing to fix.")
        
    for device, ip in affected:
        name = device["Device Name"]
        user, password = device["Username"], device["Password"]
        print(f"===== {name} ({ip}) =====")
        print(f"DNS before : {', '.join(get_dns_servers(ip, user, password))}")

        fix_dns(device, ip)

        after = get_dns_servers(ip, user, password)
        lookup = test_lookup(device, ip)
        print(f"DNS after  : {', '.join(after)}")
        print(f"Lookup test: {TEST_NAME} -> {lookup or 'FAILED'}")

        if after == CORRECT_DNS and lookup:
            print(f"RESULT: {name} DNS settings updated successfully\n")
        else:
            print(f"RESULT: {name} DNS update FAILED\n")