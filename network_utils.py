import csv
import paramiko

CSV_FILE = "network_devices.csv"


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

