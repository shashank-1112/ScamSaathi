import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import Alert, ProcessedMessage
from ..services import handle_inbound
from . import client

log = logging.getLogger(__name__)
router = APIRouter()


def valid_signature(body: bytes, header: str | None, secret: str) -> bool:
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header.removeprefix("sha256="), expected)


@router.get("/webhooks/whatsapp")
def verify(request: Request):
    s = get_settings()
    q = request.query_params
    if (
        s.wa_verify_token
        and q.get("hub.mode") == "subscribe"
        and hmac.compare_digest(q.get("hub.verify_token", ""), s.wa_verify_token)
    ):
        return Response(q.get("hub.challenge", ""), media_type="text/plain")
    raise HTTPException(403)


def _first_time(db: Session, message_id: str) -> bool:
    db.add(ProcessedMessage(wa_message_id=message_id))
    try:
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False


@router.post("/webhooks/whatsapp")
async def receive(request: Request, db: Session = Depends(get_db)):
    s = get_settings()
    body = await request.body()
    if s.wa_app_secret or not s.is_dev:
        if not valid_signature(body, request.headers.get("x-hub-signature-256"), s.wa_app_secret):
            raise HTTPException(401, "Bad signature")
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(400, "Invalid JSON") from None

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            names = {c.get("wa_id"): (c.get("profile") or {}).get("name") for c in value.get("contacts", [])}
            for msg in value.get("messages", []):
                if not msg.get("id") or not _first_time(db, msg["id"]):
                    continue
                process_message(db, msg, names.get(msg.get("from")))
    # Always 200 so Meta doesn't retry messages we've already handled.
    return {"ok": True}


def process_message(db: Session, msg: dict, name: str | None) -> None:
    kind = msg.get("type")
    phone = msg.get("from", "")
    text, image, mime = None, None, "image/jpeg"
    if kind == "text":
        text = (msg.get("text") or {}).get("body")
    elif kind == "image":
        img = msg.get("image") or {}
        text = img.get("caption")
        media = client.fetch_media(img.get("id", ""))
        if media:
            image, mime = media
        else:
            image = b""  # tells the service a picture arrived but couldn't be read
    elif kind == "button":
        text, kind = (msg.get("button") or {}).get("text"), "text"
    try:
        outgoing = handle_inbound(
            db, phone, text, name=name, image=image if kind == "image" else None, mime=mime, kind=kind
        )
    except Exception:
        log.exception("Failed to handle message %s", msg.get("id"))
        return
    for out in outgoing:
        ok = client.send(out)
        if ok and out.alert_id and (alert := db.get(Alert, out.alert_id)):
            alert.whatsapp_sent = True
    db.commit()
