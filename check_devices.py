import subprocess
from read_devices import load_devices

# devices the lab says to exclude from analysis
EXCLUDED = {"SMTP", "SW1", "SW2", "SW3", "SW4"}

def ping(ip):
    """Ping an IP twice. Return True if it replies."""
    result = subprocess.run(
        ["ping", "-c", "2", "-W", "2", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0

if __name__ == "__main__":
    for device in load_devices():
        name = device["Device Name"]
        ip = device["Device Address"]

        if name in EXCLUDED:
            status = "EXCLUDED"
        elif ip == "DHCP":
            status = "DHCP - lookup needed"
        else:
            status = "UP" if ping(ip) else "DOWN"

        print(f"{name:<10}{ip:<17}{status}")