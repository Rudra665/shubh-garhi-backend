from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder

from db import db
from models import ChatContact, Lead, LeadCreate
from notifications import send_email_notification, send_whatsapp_notification


api_router = APIRouter(prefix="/api")


@api_router.get("/")
async def root():
    return {"message": "Shubh Garhi API ok"}


@api_router.post("/leads", response_model=Lead)
async def create_lead(payload: LeadCreate):
    if not payload.name.strip() or not payload.phone.strip():
        raise HTTPException(status_code=400, detail="Name and phone are required")

    lead = Lead(**payload.model_dump())

    try:
        lead.notified_email = await send_email_notification(lead)
    except Exception:
        lead.notified_email = False

    try:
        lead.notified_whatsapp = await send_whatsapp_notification(lead)
    except Exception:
        lead.notified_whatsapp = False

    doc = jsonable_encoder(lead)
    await db.leads.insert_one(doc)
    return lead


@api_router.get("/leads", response_model=list[Lead])
async def list_leads():
    docs = await db.leads.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return docs


@api_router.post("/chatbot/contact", response_model=Lead)
async def chatbot_contact(payload: ChatContact):
    if not payload.phone.strip():
        raise HTTPException(status_code=400, detail="Phone is required")

    lead = Lead(
        name=payload.name or "Chatbot Visitor",
        phone=payload.phone,
        message=payload.question or "Submitted via chatbot",
        source="chatbot",
    )

    try:
        lead.notified_email = await send_email_notification(lead)
    except Exception:
        lead.notified_email = False

    try:
        lead.notified_whatsapp = await send_whatsapp_notification(lead)
    except Exception:
        lead.notified_whatsapp = False

    doc = jsonable_encoder(lead)
    await db.leads.insert_one(doc)
    return lead
