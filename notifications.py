import base64
import logging
import os

import httpx

from models import Lead


logger = logging.getLogger(__name__)


async def send_email_notification(lead: Lead) -> bool:
    api_key = os.environ.get("SENDGRID_API_KEY")
    from_email = os.environ.get("SENDGRID_FROM_EMAIL")
    to_email = os.environ.get("LEAD_RECIPIENT_EMAIL")
    if not (api_key and from_email and to_email):
        logger.info("SendGrid not configured; skipping email notification.")
        return False

    subject = f"New Enquiry — {lead.name} ({lead.event_type or 'Event'})"
    body = (
        f"Name: {lead.name}\n"
        f"Phone: {lead.phone}\n"
        f"Event Date: {lead.event_date or '-'}\n"
        f"Event Type: {lead.event_type or '-'}\n"
        f"City: {lead.city or '-'}\n"
        f"Message: {lead.message or '-'}\n"
        f"Source: {lead.source}\n"
        f"Received: {lead.created_at.isoformat()}\n"
    )
    payload = {
        "personalizations": [{"to": [{"email": to_email}], "subject": subject}],
        "from": {"email": from_email, "name": "Shubh Garhi Website"},
        "content": [{"type": "text/plain", "value": body}],
    }

    try:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
            )
        if r.status_code in (200, 202):
            return True
        logger.warning("SendGrid failed: %s %s", r.status_code, r.text)
    except Exception as e:
        logger.exception("SendGrid error: %s", e)
    return False


async def send_whatsapp_notification(lead: Lead) -> bool:
    sid = os.environ.get("TWILIO_ACCOUNT_SID")
    token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_wa = os.environ.get("TWILIO_WHATSAPP_FROM")
    to_wa = os.environ.get("LEAD_RECIPIENT_WHATSAPP")
    if not (sid and token and from_wa and to_wa):
        logger.info("Twilio not configured; skipping WhatsApp notification.")
        return False

    body = (
        f"New Enquiry — Shubh Garhi\n"
        f"Name: {lead.name}\nPhone: {lead.phone}\n"
        f"Date: {lead.event_date or '-'} | Type: {lead.event_type or '-'}\n"
        f"City: {lead.city or '-'}\nMessage: {lead.message or '-'}"
    )
    try:
        auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
                headers={"Authorization": f"Basic {auth}"},
                data={"From": from_wa, "To": to_wa, "Body": body},
            )
        if r.status_code in (200, 201):
            return True
        logger.warning("Twilio failed: %s %s", r.status_code, r.text)
    except Exception as e:
        logger.exception("Twilio error: %s", e)
    return False
