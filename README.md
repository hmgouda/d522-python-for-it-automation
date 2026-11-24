<strong> **DO NOT DISTRIBUTE OR PUBLICLY POST SOLUTIONS TO THESE LABS. MAKE ALL FORKS OF THIS REPOSITORY WITH SOLUTION CODE PRIVATE. PLEASE REFER TO THE STUDENT CODE OF CONDUCT AND ETHICAL EXPECTATIONS FOR COLLEGE OF INFORMATION TECHNOLOGY STUDENTS FOR SPECIFICS. ** </strong>

# D522 Task 2: DNS Monitoring and Prevention

## Purpose/Overview
These scripts protect the network after the DNS outage from Task 1. They back up the DNS server records, keep an inventory of network devices, check that each device is reachable, open helpdesk tickets for problems, detect and correct unauthorized DNS settings, and log when DNS is working correctly. Alerts are sent by email to the network administrator.

## Requirements
* Python 3.x (tested with Python 3.12)
* Python modules: paramiko (SSH) and requests (helpdesk API)
* Standard library modules: csv, os, datetime, subprocess, smtplib, email
* Network access to the lab devices, the router (10.10.10.1), the SMTP server (10.10.10.100, port 1025), and the helpdesk API (10.10.10.200, port 5000)
* SSH login on the Ubuntu devices with passwordless sudo

Install the modules:

```
python3 -m venv .venv
source .venv/bin/activate
pip install paramiko requests
```

## Usage Instructions
Run each script from the repository folder in this order:

```
python3 backup_dns_config.py       # Part B: run first, before any changes
python3 device_inventory.py        # Part C1
python3 monitor_availability.py    # Part C2
python3 create_device_tickets.py   # Part C3
python3 dns_remediation.py         # Part C4
python3 dns_health_log.py          # Part C5
```

The scripts take no command line arguments. Device details are read from network_devices.csv.

## Configuration Variables
Shared settings are in network_utils.py unless noted.

| Variable | Type | Description |
|---|---|---|
| CSV_FILE | string | Device list file (network_devices.csv) |
| EXCLUDED | set | Devices that are not monitored: SMTP and switches SW1 to SW4 |
| ROUTER_IP, ROUTER_USER, ROUTER_PASS | string | Router login used to read DHCP leases |
| DEVICE_USER, DEVICE_PASS | string | SSH login for the Ubuntu devices |
| VALID_DNS | set | Approved DNS servers: 10.10.10.10, 10.10.10.20, and 127.0.0.1 (local BIND on the DNS servers) |
| SMTP_HOST, SMTP_PORT | string, integer | Mail server for notifications |
| SENDER, RECIPIENT | string | Notification email addresses |
| API_URL, API_TOKEN | string | Helpdesk web service address and access token |
| BACKUP_DIR | string | Backup folder name, set in backup_dns_config.py |
| SERVERS | dictionary | Maps DNS1 and DNS2 to the Server-1 and Server-2 folders, set in backup_dns_config.py |
| EXPECTED_DNS | list | DNS servers written during a fix, set in dns_remediation.py |
| FIX_COMMAND | string | Command that rewrites /etc/resolv.conf, set in dns_remediation.py |
| LOG_FILE | string | Health log file (dns_health.log), set in dns_health_log.py |

## Data Structures
* Each device from the CSV is a dictionary, for example {"Device Name": "DNS1", "Device Address": "10.10.10.10", ...}. load_devices() returns a list of these dictionaries.
* get_dhcp_leases() returns a dictionary of device name to IP address for the DHCP devices (PC1 to PC4).
* get_zones() returns a list of (zone name, file path) tuples read from named.conf.local.
* find_unavailable_devices() returns a list of dictionaries with the name, IP address, and time checked for each device that did not reply.
* get_dns_servers() returns a list of the DNS server IP addresses a device is using.
* check_dns_settings() returns a list of dictionaries with the name, IP address, DNS servers, any servers that are not approved ("bad"), and the time checked.
* create_ticket() and update_ticket() return the ticket from the helpdesk API as a dictionary (id, title, status, priority, and other fields).

## Logic Overview
**network_utils.py** holds the shared functions: load_devices, ssh_run, ping, get_dhcp_leases, get_device_ip, send_email, create_ticket, update_ticket, and get_dns_servers.

**backup_dns_config.py (Part B)**
1. Find DNS1 and DNS2 in the device list.
2. Connect to each server over SSH and read /etc/bind/named.conf.local.
3. Find each zone and its record file.
4. Read each record file. The DNS2 copy is stored in binary (raw) format, so it is converted to text with named-compilezone.
5. Save everything to DNS-Backup/Server-1/record-config.txt and DNS-Backup/Server-2/record-config.txt.

**device_inventory.py (Part C1)**
1. Read network_devices.csv with csv.DictReader.
2. Remove extra spaces from each value.
3. Print a table of all devices and mark which ones are monitored.

**monitor_availability.py (Part C2)**
1. Load the device list and skip the excluded devices.
2. Look up the current IP address of each DHCP device from the router's DHCP leases.
3. Ping each device and print a table showing UP or DOWN.
4. For each device that does not reply, send a "Device Unavailable Notification" email using the template.

**create_device_tickets.py (Part C3)**
1. Use find_unavailable_devices() from monitor_availability.py to get the devices that are down.
2. Build a ticket title and description for each one (issue type, device, IP address, time checked).
3. Send each ticket to the helpdesk API with a POST request and print the ticket number and status.

**dns_remediation.py (Part C4)**
1. Connect to each Ubuntu device over SSH and read its DNS servers from /etc/resolv.conf. If the file only points to the local systemd-resolved stub (127.0.0.53), read the real servers with resolvectl.
2. Compare the servers to the approved list and print a table showing OK or ALTERED.
3. For each altered device: send a "DNS Setting Altered Notification" email using the template, then create a helpdesk ticket.
4. Rewrite /etc/resolv.conf with the approved servers (10.10.10.10 and 10.10.10.20) and check the device again.
5. If the fix worked, update the ticket status to resolved with a PATCH request.
6. Print the table again to show the corrected configuration.

**dns_health_log.py (Part C5)**
1. Use check_dns_settings() from dns_remediation.py to check every device.
2. Add one line per device to dns_health.log with the date, time, level, device name, IP address, and DNS servers.
3. Devices with correct DNS are logged as INFO. Devices with altered DNS are logged as WARNING.
4. Print how many devices have correct DNS settings.

## Example Execution/Output
```
$ python3 backup_dns_config.py
DNS1: backed up 4 zone(s) to DNS-Backup/Server-1/record-config.txt
DNS2: backed up 1 zone(s) to DNS-Backup/Server-2/record-config.txt

Backup complete. Files saved in the DNS-Backup folder.
```

```
$ python3 device_inventory.py
Network Device Inventory - 2026-11-23 03:25:04
Total devices: 16

ID    Name     Address         Location  OS           Monitored
----------------------------------------------------------------
1001  API      10.10.10.200    Services  Ubuntu       Yes
...
1016  SW4      None            Services  OpenvSwitch  No (excluded)
```

```
$ python3 monitor_availability.py
Name     IP Address       Status
--------------------------------------
API      10.10.10.200     UP
DB       10.10.10.210     UP
...
SVR2     192.168.30.210   UP

All monitored devices are available. No notification sent.
```

```
$ python3 dns_remediation.py
DNS Configuration Check - 2026-11-24 07:17:03

Name     IP Address       DNS Servers                          Status
----------------------------------------------------------------------
API      10.10.10.200     10.10.10.10, 10.10.10.20             OK
...
SVR1     192.168.20.210   203.0.113.10                         ALTERED
SVR2     192.168.30.210   203.0.113.10                         ALTERED

2 device(s) with altered DNS. Starting remediation...

SVR1 (192.168.20.210)
  Alert email sent: DNS Configuration Alert: SVR1 (192.168.20.210)
  Ticket #4 created | open
  DNS corrected to: 10.10.10.10, 10.10.10.20
  Ticket #4 updated | resolved
...

DNS Configuration After Remediation - 2026-11-24 07:18:04
...
SVR1     192.168.20.210   10.10.10.10, 10.10.10.20             OK
SVR2     192.168.30.210   10.10.10.10, 10.10.10.20             OK
```

```
$ python3 dns_health_log.py
DNS Health Log - 2026-11-24 08:04:47

10 of 10 devices have correct DNS settings.
Entries appended to dns_health.log

$ tail -2 dns_health.log
2026-11-24 08:05:03 | INFO | SVR1 | 192.168.20.210 | DNS functioning correctly (10.10.10.10, 10.10.10.20)
2026-11-24 08:05:05 | INFO | SVR2 | 192.168.30.210 | DNS functioning correctly (10.10.10.10, 10.10.10.20)
```
