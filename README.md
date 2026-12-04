# D522 – Python for IT Automation

Python scripts written for the WGU course **D522 – Python for IT Automation**. The work was done in a simulated enterprise network (GNS3 lab) with Ubuntu hosts, a VyOS router, two BIND DNS servers, an SMTP server (MailHog), and a helpdesk REST API.

Each task lives on its own branch. `main` holds only this overview.

| Branch | Task | Focus |
|---|---|---|
| [`Task1`](https://github.com/hmgouda/d522-python-for-it-automation/tree/Task1) | Incident Response and Remediation | Find and fix a DNS outage and rogue DNS settings, then alert, ticket, and report the resolution |
| [`Task2`](https://github.com/hmgouda/d522-python-for-it-automation/tree/Task2) | DNS Monitoring and Prevention | Back up DNS, continuously monitor device availability and DNS settings, auto-remediate, and log DNS health |

## Task 1 – Incident Response and Remediation

A DNS outage hit the network, and several hosts had been pointed at a rogue DNS server. The Task 1 scripts work through the incident from detection to resolution:

| Script | What it does |
|---|---|
| `read_devices.py` | Loads the device inventory from `network_devices.csv` |
| `check_devices.py` | Pings each device, reads DHCP leases from the router, and flags hosts using unapproved DNS servers |
| `check_dns_service.py` | Checks the BIND (`named`) service status on the DNS server and tests a lookup |
| `restart_dns_service.py` | Enables and restarts the DNS service, then confirms it is active and resolving |
| `fix_dns_settings.py` | Rewrites `/etc/resolv.conf` on compromised hosts with the approved DNS servers |
| `alert_email.py` | Emails stakeholders an urgent alert listing the compromised devices |
| `create_tickets.py` | Opens a helpdesk ticket for each affected device through the REST API |
| `resolution_email.py` | Reads the open tickets, verifies each device is fixed, and sends the resolution email |

## Task 2 – DNS Monitoring and Prevention

Task 2 builds on Task 1 to keep the outage from happening again. The monitoring scripts run continuously (every 30 seconds) until stopped.

| Script | What it does |
|---|---|
| `network_utils.py` | Shared helpers: CSV loading, SSH, ping, DHCP lookup, email, and helpdesk API calls |
| `backup_dns_config.py` | Backs up the zone records from both DNS servers into `DNS-Backup/` |
| `device_inventory.py` | Prints the device inventory and which devices are monitored |
| `monitor_availability.py` | Pings devices and emails one alert per outage |
| `create_device_tickets.py` | Opens one helpdesk ticket per unavailable device |
| `dns_remediation.py` | Detects altered DNS settings, alerts, opens a ticket, fixes the host, and marks the ticket resolved |
| `dns_health_log.py` | Writes INFO/WARNING DNS health entries to `dns_health.log` |

The `Task2` branch also includes screenshots of each part running in the lab and a detailed README.

## Tech

Python 3.12 · `paramiko` (SSH) · `requests` (REST API) · `smtplib` / `email` · `csv` · `subprocess`

## Notes

- The scripts were written for the WGU lab environment and depend on its hosts, addresses, and services.
- Lab credentials and the helpdesk API token have been replaced with `REDACTED` placeholders, so the scripts will not run as-is.
- To browse a task, switch branches: `git checkout Task1` or `git checkout Task2`.
