import time
from datetime import datetime

from check_devices import ssh_run
from check_dns_service import (DNS_SERVER, USERNAME, PASSWORD, SERVICE,
                               TEST_NAME, get_hostname, get_service_status,
                               get_service_details, test_dns_query)


def restart_service(ip=DNS_SERVER):
    """Enable the DNS service at boot and restart it (needs sudo)."""
    command = (f"sudo -n systemctl enable {SERVICE} 2>&1 && "
               f"sudo -n systemctl restart {SERVICE} 2>&1")
    return ssh_run(ip, USERNAME, PASSWORD, command).strip()


def wait_until_active(ip=DNS_SERVER, timeout=15):
    """Check the service once per second until it is active or time runs out."""
    for _ in range(timeout):
        status = get_service_status(ip)
        if status == "active":
            return status
        time.sleep(1)
    return get_service_status(ip)


if __name__ == "__main__":
    print(f"DNS Service Restart - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    print(f"Connected to {get_hostname()} ({DNS_SERVER})")
    print(f"Status before restart: {get_service_status()}\n")

    print(f"Enabling and restarting {SERVICE}...")
    output = restart_service()
    if output:
        print(output)

    status = wait_until_active()
    print()
    print(get_service_details())

    answer = test_dns_query()
    print(f"Service state : {status}")
    print(f"DNS query test: {TEST_NAME} -> {answer or 'NO RESPONSE'}\n")

    if status == "active" and answer:
        print("RESULT: DNS service is UP - restart successful")
    else:
        print("RESULT: DNS service restart failed - check the server logs")