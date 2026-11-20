from check_devices import ssh_run
from check_dns_service import DNS_SERVER, USERNAME, PASSWORD, SERVICE, get_service_status

print (f"Current {SERVICE} status on {DNS_SERVER}: {get_service_status()}")

# Confirm the ubuntu account can run sudo without a password prompt
check = ssh_run(DNS_SERVER, USERNAME, PASSWORD, "sudo -n true && echo SUDO_OK")
print(f"Sudo Check: {check.strip() or 'FAILED'}")

print(f"Restart command to run: sudo systemctl enable --now {SERVICE}")