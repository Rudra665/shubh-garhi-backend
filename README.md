# Shubh Garhi Backend

FastAPI backend for the Shubh Garhi project.

## Requirements

- Python 3.10+ recommended
- MongoDB running locally or a MongoDB Atlas connection string

## Project structure

- `main.py` — FastAPI app entrypoint
- `server.py` — compatibility wrapper that imports `app` from `main.py`
- `config.py` — environment/config loading
- `db.py` — MongoDB connection
- `models.py` — request/response models
- `notifications.py` — SendGrid and Twilio notification helpers
- `routes.py` — API routes

## Setup

### 1) Create and activate a virtual environment

On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2) Install dependencies

```bash
pip install fastapi uvicorn motor python-dotenv httpx
```

### 3) Configure environment variables

Update `.env` in the project root.

Minimum values:

```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=shubh_garhi
CORS_ORIGINS=*
```

Optional notification settings:

```env
SENDGRID_API_KEY=
SENDGRID_FROM_EMAIL=
LEAD_RECIPIENT_EMAIL=
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_WHATSAPP_FROM=
LEAD_RECIPIENT_WHATSAPP=
```

If you are using MongoDB Atlas, replace `MONGO_URL` with your Atlas connection string.

### 4) Run the app

```bash
uvicorn server:app --reload
```

You can also run:

```bash
uvicorn main:app --reload
```

## API routes

- `GET /api/` — health check
- `POST /api/leads` — create a lead
- `GET /api/leads` — list leads
- `POST /api/chatbot/contact` — submit chatbot contact data

## Notes

- If MongoDB is not available, the app will still import with the current safe defaults, but lead-related routes will fail until the database is reachable.
- Notification services are optional. If the related environment variables are missing, the app skips sending email/WhatsApp notifications.
