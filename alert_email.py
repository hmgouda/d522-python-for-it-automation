import smtplib
from datetime import datetime
from email import policy
from email.message import EmailMessage

from check_devices import check_device, get_dhcp_leases
from read_devices import load_devices

SMTP_HOST = "10.10.10.100"
SMTP_PORT = 1025
SENDER = "monitoring@d522.wgu.internal"
RECIPIENT = "stakeholders@d522.wgu.internal"
SUBJECT = "URGENT: Device Compromise Detected-Immediate Attention Required"

def find_compromised_devices():
    """Scan every device and return a list of the compromised ones."""
    leases = get_dhcp_leases()
    compromised = []
    for device in load_devices():
        ip, ping_status, dns_status = check_device(device, leases)
        if dns_status.startswith("COMPROMISED"):
            rogue = dns_status.split("rogue DNS ", 1)[1]
            compromised.append({
                "name": device["Device Name"],
                "ip": ip,
                "service": f"DNS (using rogue server {rogue})",
                "checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
    return compromised

def build_alert_body(devices):
    """Fill in the Incident Alert email template."""
    blocks = []
    for d in devices:
        blocks.append(
            f"Device Name: {d['name']}\n"
            f"IP Address: {d['ip']}\n"
            f"Service: {d['service']}\n"
            f"Last Checked: {d['checked']}"
        )
    device_text = "\n\n".join(blocks)

    return(
        "Dear Stakeholders,\n\n"
        "This is an automated alert to inform you that the following device(s) "
        "have been identified as compromised during the recent network scan:\n\n"
        f"{device_text}\n\n"
        "Immediate investigation and remediation are recommended to prevent "
        "further impact.\n\n"
        "If you have any questions or require additional information, please "
        "contact the IT support team.\n\n"
        "Best regards,\n"
        "Network Monitoring System\n"
    )


def send_email(subject, body):
    """Send an email through the lab SMTP server (reused by the resolution email)."""
    msg = EmailMessage(policy=policy.default.clone(max_line_length=998))
    msg["Subject"] = subject
    msg["From"] = SENDER
    msg["To"] = RECIPIENT
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.send_message(msg)


if __name__ == "__main__":
    print(f"Incident Alert - {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("Scanning devices...\n")
    devices = find_compromised_devices()

    if not devices:
        print("No compromised devices found. No alert sent.")
    else:
        send_email(SUBJECT, build_alert_body(devices))
        print(f"Alert email sent to {RECIPIENT}")
        print(f"Compromised devices reported: {len(devices)}")
        for d in devices:
            print(f" - {d['name']} ({d['ip']}) - {d['service']}")