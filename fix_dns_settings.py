from check_devices import ssh_run, check_device, get_dhcp_leases
from read_devices import load_devices

INSPECT = ("ls -l /etc/resolv.conf; "
           "lsattr /etc/resolv.conf 2>&1; "
           "echo '---contents:'; cat /etc/resolv.conf; "
           "echo '---systemd-resolved:'; systemctl is-active systemd-resolved; "
           "echo '---cron:'; sudo -n grep -rl resolv /etc/cron* /var/spool/cron 2>/dev/null")
leases = get_dhcp_leases()
for device in load_devices():
    ip, ping_status, dns_status = check_device(device, leases)
    if dns_status.startswith("COMPROMISED"):
        print(f"===== {device['Device Name']} ({ip}) - {dns_status} =====")
        print(ssh_run(ip, device["Username"], device["Password"], INSPECT))