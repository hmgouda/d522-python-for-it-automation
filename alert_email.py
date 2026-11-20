import smtplib
from email.message import EmailMessage

SMTP_HOST = "10.10.10.100"
SMTP_PORT = 1025

msg = EmailMessage()
msg["Subject"] = "URGENT: Device Compromise Detected-Immediate Attention Required"
msg["From"] = "monitoring@d55.wgu.internal"
msg["To"] = "stakeholders@d552.wgu.internal"
msg.set_content("Test alert from the network monitoring script.")

with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
    server.send_message(msg)

print("Test Email sent.")