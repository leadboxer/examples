import base64
import hashlib
import hmac
import json
import time

import pytest
from fastapi.testclient import TestClient

import main

SECRET = "whsec_" + base64.b64encode(b"a-test-secret").decode()
LEAD = {"type": "lead", "data": {"trigger": "visited", "lead": {"score": 72, "organization": {"name": "Acme BV"}}}}


@pytest.fixture
def handled(monkeypatch):
    monkeypatch.setenv("LEADBOXER_WEBHOOK_SECRET", SECRET)
    main.seen.clear()
    events = []
    monkeypatch.setattr(main, "handle", events.append)
    return events


def send(event=LEAD, message_id="msg_1", age=0, tamper=False, headers=None):
    body = json.dumps(event).encode()
    timestamp = str(int(time.time()) - age)
    signature = base64.b64encode(hmac.new(b"a-test-secret", f"{message_id}.{timestamp}.".encode() + body, hashlib.sha256).digest()).decode()
    if headers is None:
        headers = {"webhook-id": message_id, "webhook-timestamp": timestamp, "webhook-signature": f"v1,{signature}"}
    return TestClient(main.app).post("/leadboxer/webhook", content=body + b" " * tamper, headers=headers).status_code


def test_accepts_a_signed_message_once(handled):
    assert [send(), send()] == [200, 200]
    assert handled == [LEAD]


@pytest.mark.parametrize("bad", [
    {"tamper": True}, {"age": 600}, {"headers": {}},
    {"headers": {"webhook-id": "x", "webhook-timestamp": "soon", "webhook-signature": "v1,abc"}},
    {"headers": {"webhook-id": "x", "webhook-timestamp": "1", "webhook-signature": "é".encode()}},
])
def test_refuses_anything_else(handled, bad):
    assert send(**bad) == 401
    assert handled == []


@pytest.mark.parametrize("event", [
    LEAD, {"type": "lead", "data": {"trigger": "visited", "lead": {}}},
    {"type": "credits.threshold_reached", "data": {"threshold": 80}}, {"type": "webhook.test", "data": {}},
])
def test_handles_every_event_type(event):
    main.handle(event)
