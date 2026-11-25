import csv
import smtplib
import subprocess

from email import policy
from email.message import EmailMessage

import paramiko
import requests

CSV_FILE = "network_devices.csv"
EXCLUDED = {"SMTP", "SW1", "SW2", "SW3", "SW4"}     # lab instructions: do not monitor

ROUTER_IP = "10.10.10.1"
ROUTER_USER = "vyos"
ROUTER_PASS = "REDACTED"

DEVICE_USER = "ubuntu"
DEVICE_PASS = "REDACTED"
VALID_DNS = {"10.10.10.10", "10.10.10.20", "127.0.0.1"} # DNS1, DNS2, and local BIND on the DNS servers

SMTP_HOST = "10.10.10.100"
SMTP_PORT = 1025
SENDER = "monitoring@d522.wgu.internal"
RECIPIENT = "network.admin@d522.wgu.internal"

CHECK_INTERVAL = 30     # seconds between monitoring cycles

API_URL = "http://10.10.10.200:5000"
API_TOKEN = "REDACTED_API_TOKEN"
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}


def load_devices(path=CSV_FILE):
    """Read the network device CSV and return a list of device dictionaries."""
    devices = []
    with open(path, newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            #remove stray spaces from keys and values (e.g. "Services ")
            clean = {key.strip(): value.strip() for key, value in row.items()}
            devices.append(clean)
    return devices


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


def ping(ip):
    """Ping an IP twice. Return True if it replies."""
    result = subprocess.run(
        ["ping", "-c", "2", "-W", "2", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def get_dhcp_leases():
    """Ask the router for its DHCP leases. Return {DEVICE NAME: IP}."""
    output = ssh_run(ROUTER_IP, ROUTER_USER, ROUTER_PASS,
                     "/opt/vyatta/bin/vyatta-op-cmd-wrapper show dhcp server leases")
    leases = {}
    for line in output.splitlines():
        parts = line.split()
        # lease rows start with an IP address, e.g. 192.168.10.102
        if parts and parts[0][0].isdigit() and parts[0].count(".") == 3:
            hostname = parts[-2].upper()    # hostname is the second-to-last column
            leases[hostname] = parts[0]
    return leases


def get_device_ip(device, leases):
    """Return the device's IP. DHCP devices are looked up in the router leases."""
    ip = device["Device Address"]
    if ip == "DHCP":
        return leases.get(device["Device Name"])    # None if no lease found
    return ip


def send_email(subject, body):
    """Send an email through the lab SMTP server."""
    msg = EmailMessage(policy=policy.default.clone(max_line_length=998))
    msg["Subject"] = subject
    msg["From"] = SENDER
    msg["To"] = RECIPIENT
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.send_message(msg)


def create_ticket(title, description, priority="high"):
    """Create a helpdesk ticket. return the new ticket as a dictionary."""
    ticket = {
        "title": title,
        "description": description,
        "priority": priority,
        "status": "open",
        "requester_email": SENDER,
    }
    response = requests.post(f"{API_URL}/api/tickets", json=ticket,
                             headers=HEADERS, timeout=5)
    response.raise_for_status()
    return response.json()


def update_ticket(ticket_id, changes):
    """Update fields on an existing ticket (used to resolve tickets in C4)."""
    response = requests.patch(f"{API_URL}/api/tickets/{ticket_id}", json=changes,
                              headers=HEADERS, timeout=5)
    response.raise_for_status()
    return response.json()


def get_dns_servers(ip, username=DEVICE_USER, password=DEVICE_PASS):
    """Return the list of DNS server IPs a device is actually using."""
    servers = []
    output = ssh_run(ip, username, password, "cat /etc/resolv.conf")
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] == "nameserver":
            servers.append(parts[1])

    # 127.0.0.53 is the systemd-resolved stub, so ask resolvectl for the real servers
    if servers == ["127.0.0.53"]:
        servers = []
        output = ssh_run(ip, username, password, "resolvectl dns")
        for line in output.splitlines():
            if ":" in line:
                servers += line.split(":", 1)[1].split()
    return list(dict.fromkeys(servers)) # remove duplicates, keep order