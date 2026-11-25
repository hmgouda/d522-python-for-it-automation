import time
from datetime import datetime

from dns_remediation import check_dns_settings
from network_utils import CHECK_INTERVAL

LOG_FILE = "dns_health.log"


def write_log(results, path=LOG_FILE):
    """Append one entry per device: INFO if DNS is correct, WARNING if altered."""
    ok = 0
    with open(path, "a") as log:
        for r in results:
            servers = ", ".join(r["servers"])
            if r["bad"]:
                log.write(f"{r['checked']} | WARNING | {r['name']} | {r['ip']} | "
                          f"DNS setting altered ({servers})\n")
            else:
                log.write(f"{r['checked']} | INFO | {r['name']} | {r['ip']} | "
                          f"DNS functioning correctly ({servers})\n")
                ok += 1
    return ok


def monitor():
    """Log DNS health every CHECK_INTERVAL seconds until stopped with Ctrl+C."""
    print(f"Continuous DNS health logging started "
          f"(every {CHECK_INTERVAL} seconds). Press Ctrl+C to stop.")
    try:
        while True:
            print(f"\nDNS Health Log - {datetime.now():%Y-%m-%d %H:%M:%S}")
            try:
                results = check_dns_settings()
                ok = write_log(results)
                print(f"{ok} of {len(results)} devices have correct DNS settings.")
                print(f"Entries appended to {LOG_FILE}")
            except Exception as error:      # e.g. router unreachable for DHCP leases
                print(f"Check failed ({error}). Retrying next cycle.")
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\nDNS health logging stopped.")


if __name__ == "__main__":
    monitor()