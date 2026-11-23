import csv
from datetime import datetime

CSV_FILE = "network_devices.csv"
EXCLUDED = {"SMTP", "SW1", "SW2", "SW3", "SW4"}     # not monitored (lab instructions)


def read_inventory(path=CSV_FILE):
    """Read the device CSV and return a list of device dictionaries."""
    devices = []
    with open(path, newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            # remove stray spaces from keys and values (e.g. "Services ")
            devices.append({key.strip(): value.strip() for key, value in row.items()})
    return devices


if __name__ == "__main__":
    devices = read_inventory()
    print(f"Network Device Inventory - {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Total devices: {len(devices)}\n")
    print(f"{'ID':<6}{'Name':<9}{'Address':<16}{'Location':<10}{'OS':<13}{'Monitored'}")
    print("-" * 64)
    for d in devices:
        monitored = "No (excluded)" if d["Device Name"] in EXCLUDED else "Yes"
        print(f"{d['Device ID']:<6}{d['Device Name']:<9}{d['Device Address']:<16}"
              f"{d['Location']:<10}{d['OS']:<13}{monitored}")