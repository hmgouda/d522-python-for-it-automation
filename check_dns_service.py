import subprocess
from datetime import datetime

from check_devices import ssh_run

DNS_SERVER = "10.10.10.20"
USERNAME = "ubuntu"
PASSWORD = "REDACTED"
SERVICE = "named"
TEST_NAME = "ns1.d522.wgu.internal"


def get_hostname(ip=DNS_SERVER):
    """Return the hostname of the DNS server."""
    return ssh_run(ip, USERNAME, PASSWORD, "hostname").strip()


def get_service_status(ip=DNS_SERVER):
    """Return the DNS service state: active, inactive, or failed"""
    return ssh_run(ip, USERNAME, PASSWORD,
                   f"systemctl is-active {SERVICE}").strip()


def get_service_details(ip=DNS_SERVER):
    """Return the first lines of 'systemctl status' for the DNS service."""
    return ssh_run(ip, USERNAME, PASSWORD,
                   f"systemctl status {SERVICE} --no-pager | head -3")


def test_dns_query(ip=DNS_SERVER):
    """Ask the DNS server to resolve a name. Return the answer, or None."""
    result = subprocess.run(
        ["dig", f"@{ip}", TEST_NAME, "+short", "+time=2", "+tries=1"],
        capture_output=True, text=True)
    answer = result.stdout.strip()
    if result.returncode == 0 and answer and not answer.startswith(";;"):
        return answer
    return None


if __name__ == "__main__":
    print(f"DNS Service Check - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    print(f"Connected to {get_hostname()} ({DNS_SERVER})\n")

    status = get_service_status()
    print(get_service_details())

    answer = test_dns_query()
    print(f"Service state : {status}")
    print(f"DNS query test: {TEST_NAME} -> {answer or 'NO RESPONSE'}\n")

    if status == "active" and answer:
        print("RESULT: DNS service is UP")
    else:
        print("RESULT: DNS service is DOWN - restart required")