from datetime import datetime

from network_utils import (EXCLUDED, VALID_DNS, load_devices, get_dhcp_leases,
                           get_device_ip, get_dns_servers)


def check_dns_settings():
    """SSH into each Ubuntu device and compare its DNS servers to the approved list."""
    leases = get_dhcp_leases()
    results = []
    for device in load_devices():
        name = device["Device Name"]
        if name in EXCLUDED or device["OS"] != "Ubuntu":
            continue
        ip = get_device_ip(device, leases)
        servers = get_dns_servers(ip)
        bad = [s for s in servers if s not in VALID_DNS]
        results.append({
            "name": name,
            "ip": ip,
            "servers": servers,
            "bad": bad,
            "checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
    return results


if __name__ == "__main__":
    print("DNS Configuration Check")
    print(f"{'Name':<8} {'IP Address':<16} {'DNS Servers':<36} Status")
    print("-" * 70)
    for r in check_dns_settings():
        status = "ALTERED" if r["bad"] else "OK"
        print(f"{r['name']:<8} {r['ip']:<16} {', '.join(r['servers']):<36} {status}")