
import os
import json
import urllib.request
import urllib.error


def send_complaint_email(
    recipient_email,
    citizen_email,
    subject,
    email_body
):
    """
    Send citizen-approved complaint email using Resend API.
    """

    api_key = os.getenv("RESEND_API_KEY")

    sender_email = os.getenv(
        "RESEND_FROM_EMAIL",
        "onboarding@resend.dev"
    )

    if not api_key:
        return False, "RESEND_API_KEY is missing."

    if not recipient_email or not citizen_email:
        return False, "Recipient or citizen email is missing."

    if not subject or not email_body:
        return False, "Email subject or message is empty."

    payload = {
        "from": sender_email,
        "to": [recipient_email],
        "reply_to": citizen_email,
        "subject": subject,
        "text": email_body
    }

    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        url="https://api.resend.com/emails",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "AI-Government-Complaint-Assistant/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

            email_id = result.get("id", "")

            return True, (
                f"Complaint email sent successfully. Email ID: {email_id}"
            )

    except urllib.error.HTTPError as error:
        error_body = error.read().decode(
            "utf-8",
            errors="replace"
        )

        try:
            error_data = json.loads(error_body)
            error_message = error_data.get(
                "message",
                error_body
            )
        except json.JSONDecodeError:
            error_message = error_body

        return False, (
            f"Resend API error ({error.code}): {error_message}"
        )

    except urllib.error.URLError as error:
        return False, (
            f"Unable to connect to Resend: {error.reason}"
        )

    except Exception as error:
        return False, (
            f"Email sending failed: {str(error)}"
        )
