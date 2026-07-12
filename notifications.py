import logging
import os

import httpx

from models import Lead
from dotenv import load_dotenv
load_dotenv(override=True)

logger = logging.getLogger(__name__)


async def send_email_notification(lead: Lead) -> bool:
    api_key = os.environ.get("RESEND_API_KEY")
    from_email = os.environ.get("RESEND_FROM_EMAIL")
    to_email = os.environ.get("LEAD_RECIPIENT_EMAIL")
    print("DEBUG:", repr(api_key), repr(from_email), repr(to_email))
    if not (api_key and from_email and to_email):
        logger.info("Resend not configured; skipping email notification.")
        return False
    subject = f"New Enquiry — {lead.name} ({lead.event_type or 'Event'})"
    body = (
        f"Name: {lead.name}\n"
        f"Phone: {lead.phone}\n"
        f"Event Date: {lead.event_date or '-'}\n"
        f"Event Type: {lead.event_type or '-'}\n"
        f"Guest Count: {lead.guest_count or '-'}\n"
        f"Budget Range: {lead.budget_range or '-'}\n"
        f"Preferred Location(s): {lead.preferred_locations or '-'}\n"
        f"Venue / Property Name: {lead.venue_name or '-'}\n"
        f"City: {lead.city or '-'}\n"
        f"Services Needed: {lead.services_needed or '-'}\n"
        f"Message: {lead.message or '-'}\n"
        f"Source: {lead.source}\n"
        f"Received: {lead.created_at.isoformat()}\n"
    )
    payload = {
        "from": f"Shubh Garhi Website <{from_email}>",
        "to": [to_email],
        "subject": subject,
        "text": body,
    }

    try:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
            )
        print("DEBUG: Resend response", r.status_code, r.text)
        if r.status_code in (200, 201, 202):
            return True
        logger.warning("Resend failed: %s %s", r.status_code, r.text)
    except Exception as e:
        logger.exception("Resend error: %s", e)
    return False


async def send_whatsapp_notification(lead: Lead) -> bool:
    token = os.environ.get("WHATSAPP_ACCESS_TOKEN")
    phone_number_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    to_wa = os.environ.get("LEAD_RECIPIENT_WHATSAPP")

    if not (token and phone_number_id and to_wa):
        logger.info("WhatsApp Cloud API not configured; skipping WhatsApp notification.")
        return False

    body = (
        f"New Enquiry — Shubh Garhi\n"
        f"Name: {lead.name}\nPhone: {lead.phone}\n"
        f"Date: {lead.event_date or '-'} | Type: {lead.event_type or '-'}\n"
        f"City: {lead.city or '-'}\nMessage: {lead.message or '-'}"
    )
    payload = {
        "messaging_product": "whatsapp",
        "to": to_wa,
        "type": "text",
        "text": {"body": body},
    }
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.post(
                f"https://graph.facebook.com/v21.0/{phone_number_id}/messages",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json=payload,
            )
        if r.status_code in (200, 201):
            return True
        logger.warning("WhatsApp Cloud API failed: %s %s", r.status_code, r.text)
    except Exception as e:
        logger.exception("WhatsApp Cloud API error: %s", e)
    return False