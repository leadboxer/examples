"""Receives LeadBoxer webhooks: checks the signature, skips doubles, answers at once and works in the background."""
import base64
import hashlib
import hmac
import json
import logging
import os
import time
from collections import OrderedDict

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request

log = logging.getLogger("uvicorn.error")
app = FastAPI()

# Ids of the last messages. In production, keep them in your database or Redis: this list is
# lost on a restart and isn't shared between processes.
seen: OrderedDict[str, None] = OrderedDict()


def signature_is_valid(secret: str, headers, body: bytes) -> bool:
    try:
        key = base64.b64decode(secret.removeprefix("whsec_"))
        message_id, timestamp = headers["webhook-id"], headers["webhook-timestamp"]
        if abs(time.time() - int(timestamp)) > 300:
            return False
        signed = f"{message_id}.{timestamp}.".encode() + body
        expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest())
        signatures = [s.split(",", 1)[1].encode() for s in headers["webhook-signature"].split() if "," in s]
    except (KeyError, ValueError):
        return False
    return any(hmac.compare_digest(s, expected) for s in signatures)


@app.post("/leadboxer/webhook")
async def receive(request: Request, background: BackgroundTasks):
    body = await request.body()
    if not signature_is_valid(os.environ["LEADBOXER_WEBHOOK_SECRET"], request.headers, body):
        raise HTTPException(401, "Invalid signature")

    message_id = request.headers["webhook-id"]
    if message_id not in seen:
        seen[message_id] = None
        if len(seen) > 10_000:
            seen.popitem(last=False)
        background.add_task(handle, json.loads(body))
    return {"ok": True}


def handle(event: dict) -> None:
    """Your own work goes here, such as a Slack message or a CRM deal."""
    data = event["data"]
    if event["type"] == "lead":
        lead = data["lead"]
        company = lead.get("organization", {}).get("name", "Unknown company")
        page = lead.get("lastVisit", {}).get("url", "unknown page")
        log.info("%s: %s (score %s) on %s", data["trigger"], company, lead.get("score"), page)
    elif event["type"] == "credits.threshold_reached":
        log.warning("LeadBoxer credits: %s%% used", data["threshold"])
    else:
        log.info("Received %s", event["type"])
