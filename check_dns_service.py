from check_devices import ssh_run

DNS_SERVER = "10.10.10.20"
USERNAME = "ubuntu"
PASSWORD = "REDACTED"
SERVICE = "named"

hostname = ssh_run(DNS_SERVER, USERNAME, PASSWORD, "hostname").strip()
print(f"Connected to {hostname} ({DNS_SERVER})")

status = ssh_run(DNS_SERVER, USERNAME, PASSWORD,
                 f"systemctl is-active {SERVICE}").strip()
print(f"{SERVICE} service status: {status}")