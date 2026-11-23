import os
from datetime import datetime

from network_utils import load_devices, ssh_run

BACKUP_DIR = "DNS-Backup"
SERVERS = {"DNS1": "Server-1", "DNS2": "Server-2"}


def get_zones(conf_text):
    """Return a list of (zone name, file path) from named.conf.local."""
    zones = []
    zone_name = None
    for line in conf_text.splitlines():
        line = line.strip()
        if line.startswith("zone"):
            zone_name = line.split('"')[1]
        elif line.startswith("file"):
            path = line.split('"')[1]
            zones.append((zone_name, path))
    return zones


def read_zone_file(ip, user, password, zone_name, path):
    """Return the zone file as readable text."""
    if path.startswith("/var/cache/bind/"):
        command = f"sudo named-compilezone -f raw -F text -o - {zone_name} {path}"
    else:
        command = f"sudo cat {path}"
    return ssh_run(ip, user, password, command)


if __name__ == "__main__":
    for device in load_devices():
        name = device["Device Name"]
        if name not in SERVERS:
            continue

        ip = device["Device Address"]
        user = device["Username"]
        password = device["Password"]

        try:
            conf = ssh_run(ip, user, password, "cat /etc/bind/named.conf.local")
        except Exception as error:
            print(f"{name}: backup FAILED - could not connect ({error})")
            continue
        zones = get_zones(conf)

        folder = os.path.join(BACKUP_DIR, SERVERS[name])
        os.makedirs(folder, exist_ok=True)
        backup_file = os.path.join(folder, "record-config.txt")

        with open(backup_file, "w") as f:
            f.write(f"DNS Record Configuration Backup: {name} ({ip})\n")
            f.write(f"Backup taken: {datetime.now():%Y-%m-%d %H:%M:%S}\n\n")
            f.write("=== /etc/bind/named.conf.local ===\n")
            f.write(conf +"\n")
            for zone_name, path in zones:
                f.write(f"=== Zone {zone_name} ({path}) ===\n")
                f.write(read_zone_file(ip, user, password, zone_name, path) + "\n")

        print(f"{name}: backed up {len(zones)} zone(s) to {backup_file}")

    print(f"\nBackup complete. Files saved in the {BACKUP_DIR} folder.")
