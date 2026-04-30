import logging
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from webhook import process_email_webhook, verify_secret

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Charter Bot",
    description="Automated email and booking assistant for Cayman Exclusive Charters",
    version="1.0.0",
)


@app.get("/")
async def root():
    return {"status": "ok", "service": "charter-bot"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/webhook/email")
async def email_webhook(
    request: Request,
    secret: str = Query(default="", alias="secret"),
):
    """
    Inbound email webhook. Accepts POST from any email provider.

    Authentication: pass the webhook secret via:
      - Query parameter  ?secret=<value>
      - Header           X-Webhook-Secret: <value>
    """
    provided_secret = secret or request.headers.get("X-Webhook-Secret", "")
    if not verify_secret(provided_secret):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    content_type = request.headers.get("content-type", "application/json")

    if "application/json" in content_type:
        data = await request.json()
    elif (
        "multipart/form-data" in content_type
        or "application/x-www-form-urlencoded" in content_type
    ):
        form = await request.form()
        data = dict(form)
    else:
        data = await request.json()

    try:
        result = await process_email_webhook(data, content_type)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        logger.error("Webhook processing error: %s", e, exc_info=True)
        return JSONResponse(
            content={"status": "error", "message": "Internal processing error"},
            status_code=500,
        )
