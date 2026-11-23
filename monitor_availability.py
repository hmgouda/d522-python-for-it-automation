from network_utils import EXCLUDED, get_device_ip, get_dhcp_leases, load_devices, ping

leases = get_dhcp_leases()
for device in load_devices():
    name = device["Device Name"]
    if name in EXCLUDED:
        continue
    ip = get_device_ip(device, leases)
    if ping(ip):
        print(f"{name} {ip} UP")
    else:
        print(f"{name} {ip} DOWN")