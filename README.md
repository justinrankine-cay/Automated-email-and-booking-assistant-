# Automated Email & Booking Assistant

AI-powered email and booking assistant for Cayman Exclusive Charters. Receives inbound emails via webhook, classifies intent, checks Google Calendar availability, and sends professional replies via Gmail — all powered by Claude AI.

## Architecture

```
Email Provider Webhook
        |
        v
  POST /webhook/email   (FastAPI on Cloud Run)
        |
        +-- email_parser.py   parse provider-agnostic fields
        +-- ai.py             Claude: classify intent + extract booking details
        +-- calendar_client.py  check / create Google Calendar events
        +-- gmail_client.py   send reply via Gmail API
```

## Prerequisites

1. **Google Cloud project** with Cloud Run, Cloud Build, and Container Registry APIs enabled.
2. **Service account** with domain-wide delegation granted to:
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/calendar`
3. **Anthropic API key** — <https://console.anthropic.com>
4. **Email provider** (SendGrid, Mailgun, Postmark, or any) configured to POST inbound emails to your Cloud Run URL.

## Local development

```bash
cp .env.example .env
# fill in all values in .env

pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

Health check: `curl http://localhost:8080/health`

Test webhook:
```bash
curl -X POST "http://localhost:8080/webhook/email?secret=YOUR_SECRET" \
  -H "Content-Type: application/json" \
  -d '{
    "from": "guest@example.com",
    "subject": "Charter inquiry",
    "text": "Hi, I'd like to book a sunset cruise for 4 people on 2025-06-15. What is available?"
  }'
```

## Deploy to Google Cloud Run

```bash
# 1. Set your project
gcloud config set project YOUR_PROJECT_ID

# 2. Build & deploy
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/charter-bot

gcloud run deploy charter-bot \
  --image gcr.io/YOUR_PROJECT_ID/charter-bot \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "GOOGLE_CREDENTIALS_JSON=$(base64 -w 0 service-account-key.json)" \
  --set-env-vars "GMAIL_SENDER=bookings@caymanexclusivecharters.com" \
  --set-env-vars "GOOGLE_CALENDAR_ID=primary" \
  --set-env-vars "WEBHOOK_SECRET=your-secret" \
  --set-env-vars "ANTHROPIC_API_KEY=sk-ant-..."

# 3. Point your email provider webhook at:
#    https://YOUR-CLOUD-RUN-URL/webhook/email?secret=your-secret
```

## Webhook authentication

Pass the secret via query parameter or header:

```
POST https://<url>/webhook/email?secret=your-secret
# or
POST https://<url>/webhook/email
X-Webhook-Secret: your-secret
```

## Supported email provider formats

The webhook parser handles fields from SendGrid Inbound Parse, Mailgun, Postmark, and generic JSON automatically.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_CREDENTIALS_JSON` | Yes | Base64-encoded service account JSON key |
| `GMAIL_SENDER` | Yes | Sender address for outbound emails |
| `GOOGLE_CALENDAR_ID` | Yes | Calendar ID (`primary` or specific ID) |
| `WEBHOOK_SECRET` | Yes | Secret to validate incoming webhooks |
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key for Claude AI |
| `CALENDAR_DELEGATE_EMAIL` | No | Override impersonation address for Calendar (defaults to `GMAIL_SENDER`) |
