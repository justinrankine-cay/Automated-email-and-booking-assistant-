# Cayman Exclusive Charters — Automated Booking Assistant

A production-ready Python/FastAPI application that runs on **Google Cloud Run** and automates the handling of inbound charter inquiry emails for **Cayman Exclusive Charters**.

---

## What It Does

| Inquiry Type | App Behaviour |
|---|---|
| **Availability inquiry** | Checks Google Calendar, replies with open slots (or next available date) |
| **Pricing inquiry** | Replies with pricing + availability; includes personalised quote if guest count found |
| **Booking intent** | Sends deposit request email with payment instructions to confirm the charter |
| **No date found** | Sends a polite clarification email asking for preferred date/time |

Additional features:
- **Duplicate protection** — never replies to the same inquiry twice
- **Concierge commission tracking** — calculates, logs, and notifies commissions for referral bookings
- **Structured JSON logging** — Cloud Logging compatible
- **Timezone-aware** — all slot logic runs in `America/Cayman`

---

## Architecture

```
app/
├── main.py            # FastAPI app, webhook endpoint, routing logic
├── config.py          # All business constants (slots, pricing, keywords)
├── models.py          # Pydantic data models
├── parsers.py         # Date, guest count, and intent parsers
├── pricing.py         # Quote calculation helpers
├── calendar_service.py # Google Calendar API wrapper
├── availability.py    # Slot availability engine
├── email_service.py   # Gmail API sender
├── templates.py       # All email templates (premium, brand-aligned)
├── commission.py      # Concierge commission tracking + reminders
└── utils.py           # Duplicate cache, structured logger, helpers
```

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.11+ | Also works with 3.12 |
| Google Cloud project | With billing enabled |
| Google Calendar API enabled | In GCP Console |
| Gmail API enabled | In GCP Console |
| Service Account | With domain-wide delegation for Gmail send |
| Docker | For building the container image |
| `gcloud` CLI | Authenticated with your project |

---

## Google Cloud Setup

### 1. Create a Service Account

```bash
gcloud iam service-accounts create charter-bot \
  --display-name="Charter Booking Bot" \
  --project=YOUR_PROJECT_ID
```

### 2. Download the Key File

```bash
gcloud iam service-accounts keys create service-account-key.json \
  --iam-account=charter-bot@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

### 3. Enable APIs

```bash
gcloud services enable calendar-json.googleapis.com gmail.googleapis.com \
  run.googleapis.com artifactregistry.googleapis.com \
  --project=YOUR_PROJECT_ID
```

### 4. Share Your Google Calendar with the Service Account

1. Open [Google Calendar](https://calendar.google.com)
2. Settings → Your calendar → **Share with specific people**
3. Add: `charter-bot@YOUR_PROJECT_ID.iam.gserviceaccount.com`
4. Permission: **See all event details**

### 5. Enable Domain-Wide Delegation for Gmail

1. GCP Console → IAM → Service Accounts → select `charter-bot`
2. **Edit** → Enable **Domain-Wide Delegation** → Save
3. Note the **Client ID**
4. Google Workspace Admin → Security → API Controls → **Manage Domain-Wide Delegation**
5. Add the Client ID with scope: `https://www.googleapis.com/auth/gmail.send`

---

## Local Development

```bash
# Clone and enter the project
git clone <repo-url>
cd Automated-email-and-booking-assistant-

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and fill in your GOOGLE_CREDENTIALS_JSON, GMAIL_SENDER, etc.

# Run the app
uvicorn app.main:app --reload --port 8080
```

The API will be available at `http://localhost:8080`.

Interactive API docs: `http://localhost:8080/docs`

---

## Deploying to Google Cloud Run

### Option A: Build and Deploy with `gcloud` (Recommended)

```bash
# Set your project
gcloud config set project YOUR_PROJECT_ID

# Build and push the container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/charter-bot

# Deploy to Cloud Run
gcloud run deploy charter-bot \
  --image gcr.io/YOUR_PROJECT_ID/charter-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "GOOGLE_CREDENTIALS_JSON=$(base64 -w 0 service-account-key.json)" \
  --set-env-vars "GOOGLE_CALENDAR_ID=primary" \
  --set-env-vars "GMAIL_SENDER=bookings@caymanexclusivecharters.com" \
  --set-env-vars "WEBHOOK_SECRET=your-secret-token" \
  --set-env-vars "LOG_LEVEL=INFO"
```

> **Tip:** For `GOOGLE_CREDENTIALS_JSON`, pass the base-64-encoded key file contents (shown above). The app will automatically decode it.

### Option B: Using Secret Manager (More Secure)

```bash
# Store credentials as a secret
gcloud secrets create google-credentials \
  --data-file=service-account-key.json

# Grant Cloud Run access to the secret
gcloud secrets add-iam-policy-binding google-credentials \
  --member="serviceAccount:charter-bot@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Deploy referencing the secret
gcloud run deploy charter-bot \
  --image gcr.io/YOUR_PROJECT_ID/charter-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets "GOOGLE_CREDENTIALS_JSON=google-credentials:latest" \
  --set-env-vars "GMAIL_SENDER=bookings@caymanexclusivecharters.com"
```

---

## Email Provider Integration

### SendGrid Inbound Parse

1. SendGrid Dashboard → Settings → **Inbound Parse**
2. Add a hostname pointing to your domain
3. Destination URL: `https://YOUR-CLOUD-RUN-URL/webhook/email`
4. Enable "POST the raw, full MIME message" → **OFF** (use form data)

Map SendGrid fields to the webhook payload:
```json
{
  "sender": "{from}",
  "subject": "{subject}",
  "body": "{text}",
  "message_id": "{headers[Message-ID]}"
}
```

### Mailgun Routes

1. Mailgun → Receiving → **Routes** → Create Route
2. Filter: match recipient address
3. Actions: **Forward** → `https://YOUR-CLOUD-RUN-URL/webhook/email`

### Zapier

1. Trigger: **Gmail → New Email**
2. Action: **Webhooks → POST**
3. URL: `https://YOUR-CLOUD-RUN-URL/webhook/email`
4. Payload (JSON):
```json
{
  "sender": "{{from_name}} <{{from_email}}>",
  "subject": "{{subject}}",
  "body": "{{body_plain}}",
  "message_id": "{{message_id}}"
}
```
5. Add header `X-Webhook-Secret: your-secret-token` if `WEBHOOK_SECRET` is set.

---

## API Reference

### `POST /webhook/email`

Process an inbound inquiry email.

**Headers:**
- `X-Webhook-Secret: <token>` — required if `WEBHOOK_SECRET` is set

**Body:**
```json
{
  "sender": "Jane Smith <jane@example.com>",
  "subject": "Charter inquiry for March 18",
  "body": "Hi, we'd love to book a morning charter for 10 guests on March 18th.",
  "message_id": "<optional-message-id>",
  "concierge_name": null,
  "concierge_email": null,
  "concierge_commission_rate": null
}
```

**Response:**
```json
{
  "success": true,
  "message": "Inquiry processed successfully.",
  "response_type": "availability",
  "guest_email": "jane@example.com",
  "email_sent": true,
  "duplicate_skipped": false,
  "detail": {
    "requested_date": "2026-03-18",
    "is_available": true,
    "available_slots": ["Morning Charter (9:00 AM – 1:00 PM)"],
    "next_available_date": "None",
    "guest_count": 10,
    "slot_preference": "morning"
  }
}
```

---

### `POST /commission`

Create a concierge commission record.

**Body:**
```json
{
  "concierge_name": "Maria Lopez",
  "concierge_email": "maria@grandcaymanresort.com",
  "guest_name": "John Smith",
  "charter_date": "2026-04-10",
  "charter_total": 4200.00,
  "commission_rate": 0.10,
  "send_confirmation": true,
  "internal_notify_email": "captain@caymanexclusivecharters.com"
}
```

---

### `GET /health`

Returns `{"status": "healthy"}` — used by Cloud Run health checks.

---

## Charter Slots and Pricing

| Slot | Hours | Duration |
|---|---|---|
| Morning Charter | 9:00 AM – 1:00 PM | 4 hrs |
| Afternoon Charter | 2:00 PM – 6:00 PM | 4 hrs |
| Full-Day | 10:00 AM – 4:00 PM | 6 hrs |
| Full-Day | 11:00 AM – 5:00 PM | 6 hrs |
| Full-Day | 11:00 AM – 6:00 PM | 7 hrs |

| Rule | Value |
|---|---|
| Rate | $700/hr |
| Minimum | 4 hours |
| Included guests | Up to 14 |
| Extra guest fee | $75/person |
| Max guests | 25 |
| Service charge | 20% |
| Deposit | $700 |

---

## Concierge Commission Reminders

Reminders are structured as `CommissionReminder` objects and fire on three intervals:

| Trigger | Timing |
|---|---|
| Same-day | Charter date |
| 3-day | 3 days after charter |
| 7-day | 7 days after charter |

To process reminders, connect Cloud Scheduler to a daily endpoint that polls
`commission_store.list_unpaid()` and sends any due `CommissionReminder` objects.

---

## Updating Business Rules

All business constants are centralised in `app/config.py`:

- **Charter slots** → `CHARTER_SLOTS` list
- **Pricing** → `RATE_PER_HOUR`, `MINIMUM_HOURS`, `SERVICE_CHARGE_RATE`, etc.
- **Payment options** → `PAYMENT_ZELLE`, `PAYMENT_CASHAPP`, `PAYMENT_WIRE`
- **Intent keywords** → `PRICING_KEYWORDS`, `BOOKING_KEYWORDS`
- **Commission rate** → `DEFAULT_COMMISSION_RATE`

No other files need to change for routine business rule updates.

---

## Security Notes

- Never commit `service-account-key.json` or `.env` to source control.
- Use `WEBHOOK_SECRET` to prevent unauthenticated webhook calls.
- For production, store secrets in **Google Secret Manager** rather than env vars.
- The Cloud Run service account should have only the minimum required IAM roles.

---

## License

Private — Cayman Exclusive Charters © 2026
