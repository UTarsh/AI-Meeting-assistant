import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import os

def send_email(sender_email, sender_password, recipient_email, subject, body, attachment_path=None):
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject

    # Attach the email body text
    msg.attach(MIMEText(body, "plain"))

    # Attach PDF file if provided
    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
        msg.attach(part)

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)  # Gmail SMTP server
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        print(f"✅ Email sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email to {recipient_email}: {e}")
        return False


def notify_attendees(attendee_emails, action_items, email_creds, attachment_path=None, generic_body=None):
    """
    attendee_emails: list of email strings (e.g. ["abc@example.com", "def@example.com"])
    action_items: ignored in this version (pass None)
    email_creds: dict with keys: sender_email, sender_password
    attachment_path: optional path to PDF file to attach
    generic_body: string message body to send to all recipients

    Sends the same email with PDF attachment to all attendee emails.
    """
    subject = "Meeting Summary and Action Items"

    body = generic_body or (
        "Hello,\n\nPlease find attached the meeting summary, decisions, and action items.\n\nBest regards,\nAI Meeting Whisperer"
    )

    for email in attendee_emails:
        send_email(
            sender_email=email_creds["sender_email"],
            sender_password=email_creds["sender_password"],
            recipient_email=email,
            subject=subject,
            body=body,
            attachment_path=attachment_path
        )
