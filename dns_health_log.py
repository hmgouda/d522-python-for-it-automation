from dns_remediation import check_dns_settings

LOG_FILE = "dns_health.log"


if __name__ == "__main__":
    results = check_dns_settings()
    logged = 0
    with open(LOG_FILE, "a") as log:
        for r in results:
            if not r["bad"]:
                log.write(f"{r['checked']} | {r['name']} | {r['ip']} | "
                          f"DNS functioning correctly ({', '.join(r['servers'])})\n")
                logged += 1
    print(f"{logged} DNS health entries written to {LOG_FILE}")