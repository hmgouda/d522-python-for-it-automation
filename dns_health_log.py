from datetime import datetime

from dns_remediation import check_dns_settings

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


if __name__ == "__main__":
    print(f"DNS Health Log - {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    results = check_dns_settings()
    ok = write_log(results)
    print(f"{ok} of {len(results)} devices have correct DNS settings.")
    print(f"Entries appended to {LOG_FILE}")