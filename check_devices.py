import subprocess
from datetime import datetime

import paramiko

from read_devices import load_devices

EXCLUDED = {"SMTP", "SW1", "SW2", "SW3", "SW4"}
ROUTER_IP = "10.10.10.1"
ROUTER_USER = "vyos"
ROUTER_PASS = "REDACTED"
VALID_DNS = {"10.10.10.10", "10.10.10.20", "127.0.0.1"}


def ping(ip):
    """Ping an IP twice. Return True if it replies."""
    result = subprocess.run(
        ["ping", "-c", "2", "-W", "2", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def ssh_run(ip, username, password, command):
    """Connect over SSH, run one command, and return its output as text."""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(ip, username=username, password=password, timeout=5)
    try:
        stdin, stdout, stderr = client.exec_command(command)
        return stdout.read().decode()
    finally:
        client.close()


def get_dhcp_leases():
    """Ask the router for its DHCP leases. Return {DEVICE NAME: IP}."""
    output = ssh_run(ROUTER_IP, ROUTER_USER, ROUTER_PASS,
                     "/opt/vyatta/bin/vyatta-op-cmd-wrapper show dhcp server leases")
    leases = {}
    for line in output.splitlines():
        parts = line.split()
        # lease rows start with an IP address, e.g. 192.168.10.102
        if parts and parts[0][0].isdigit() and parts[0].count(".") == 3:
            hostname = parts[-2].upper() # Hostname is the second-to-last column
            leases[hostname] = parts[0]
    return leases


def get_dns_servers(ip, username, password):
    """Return the list of DNS server IPs a device is currently using."""
    servers = []

    # normal Ubuntu: ask systemd-resolved
    output = ssh_run(ip, username, password, "resolvectl dns 2>/dev/null")
    for line in output.splitlines():
        if ":" in line:
            servers.extend(line.split(":", 1)[1].split())

    # resolved is not running: read the nameserver lines in /etc/resolv.conf
    if not servers:
        output = ssh_run(ip, username, password, "cat /etc/resolv.conf")
        for line in output.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "nameserver":
                servers.append(parts[1])
    return servers


def check_device(device, leases):
    """Return (ip, ping status, dns status) for one device."""
    name = device["Device Name"]
    ip = device["Device Address"]

    if name in EXCLUDED:
        return ip, "-", "EXCLUDED"
    if ip == "DHCP":
        ip = leases.get(name)
        if ip is None:
            return "NOT FOUND", "-", "NO DHCP LEASE"

    if not ping(ip):
        return ip, "DOWN", "UNREACHABLE"
    if name == "ROUTER1":
        return ip, "UP", "N/A (router)"

    try:
        servers = get_dns_servers(ip, device["Username"], device["Password"])
    except Exception as error:
        return ip, "UP", f"SSH FAILED ({error})"

    if not servers:
        return ip, "UP", "UNKNOWN - no DNS servers found"
    rogue = [s for s in servers if s not in VALID_DNS]
    if rogue:
        return ip, "UP", "COMPROMISED - rogue DNS " + ", ".join(rogue)
    return ip, "UP", "OK (" + ", ".join(servers) + ")"


if __name__ == "__main__":
    print(f"Device Status and DNS Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    leases = get_dhcp_leases()
    print(f"{'Name':<10}{'IP Address':<17}{'Ping':<7}DNS Status")
    print("-" * 70)
    for device in load_devices():
        ip, ping_status, dns_status = check_device(device, leases)
        print(f"{device['Device Name']:<10}{ip:<17}{ping_status:<7}{dns_status}")