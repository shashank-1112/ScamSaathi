"""Thin WhatsApp Cloud API client. With WA_ENABLED=false it only records messages in OUTBOX."""

import logging

import httpx

from ..config import get_settings
from ..services import Outgoing

log = logging.getLogger(__name__)

OUTBOX: list[dict] = []  # dev/test inspection
_MAX_TEXT = 4000


def _base() -> str:
    s = get_settings()
    return f"https://graph.facebook.com/{s.wa_graph_version}"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_settings().wa_token}"}


def send(msg: Outgoing) -> bool:
    s = get_settings()
    if msg.template:
        payload = {
            "messaging_product": "whatsapp",
            "to": msg.to,
            "type": "template",
            "template": {
                "name": msg.template,
                "language": {"code": s.wa_template_lang},
                "components": [{"type": "body", "parameters": [{"type": "text", "text": p[:200]} for p in msg.params]}],
            },
        }
    else:
        payload = {
            "messaging_product": "whatsapp",
            "to": msg.to,
            "type": "text",
            "text": {"body": (msg.text or "")[:_MAX_TEXT], "preview_url": False},
        }

    if not s.wa_enabled:
        OUTBOX.append(payload)
        log.info("WA disabled, would send: %s", payload)
        return True
    try:
        r = httpx.post(f"{_base()}/{s.wa_phone_number_id}/messages", json=payload, headers=_headers(), timeout=15)
        if r.status_code >= 400:
            log.error("WhatsApp send failed %s: %s", r.status_code, r.text[:500])
            return False
        return True
    except httpx.HTTPError:
        log.exception("WhatsApp send error")
        return False


def fetch_media(media_id: str, max_bytes: int = 5_000_000) -> tuple[bytes, str] | None:
    s = get_settings()
    if not s.wa_enabled:
        return None
    try:
        meta = httpx.get(f"{_base()}/{media_id}", headers=_headers(), timeout=15).json()
        url, mime = meta.get("url"), meta.get("mime_type", "image/jpeg")
        if not url or int(meta.get("file_size") or 0) > max_bytes:
            return None
        data = httpx.get(url, headers=_headers(), timeout=30).content
        return (data, mime) if len(data) <= max_bytes else None
    except (httpx.HTTPError, ValueError):
        log.exception("WhatsApp media fetch failed")
        return None
