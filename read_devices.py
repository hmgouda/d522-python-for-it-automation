import csv
from datetime import datetime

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

if __name__ == "__main__":
    devices = load_devices()
    print(f"Network Devices List - {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Total devices: {len(devices)}\n")
    print(f"{'ID':<6}{'Name':<10}{'Address':<17}{'Location'}")
    print("-" * 45)
    for device in devices:
        print(f"{device['Device ID']:<6}{device['Device Name']:<10}"
              f"{device['Device Address']:<17}{device['Location']}")