
import smtplib
from email.message import EmailMessage

from config.settings import (
    MAIL_SERVER,
    MAIL_PORT,
    MAIL_USERNAME,
    MAIL_PASSWORD
)


def send_complaint_email(
    recipient_email,
    citizen_email,
    subject,
    email_body
):
    """
    Send citizen-approved complaint email
    using Gmail SMTP.
    """

    # Check email configuration
    if not MAIL_USERNAME or not MAIL_PASSWORD:
        return False, "Email configuration is missing."

    if not recipient_email or not citizen_email:
        return False, "Recipient or citizen email is missing."

    # Create email message
    message = EmailMessage()

    message["From"] = MAIL_USERNAME
    message["To"] = recipient_email
    message["Reply-To"] = citizen_email
    message["Subject"] = subject

    message.set_content(email_body)

    try:
        # Connect to Gmail SMTP server
        with smtplib.SMTP(MAIL_SERVER, MAIL_PORT) as server:

            server.starttls()

            server.login(
                MAIL_USERNAME,
                MAIL_PASSWORD
            )

            server.send_message(message)

        return True, "Complaint email sent successfully!"

    except Exception as error:
        return False, f"Email sending failed: {error}"
