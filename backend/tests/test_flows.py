import hashlib
import hmac
import json
import re

from app.config import get_settings
from app.models import Alert, Check, Membership
from app.whatsapp import client as wa

GUARDIAN = "919811111111"
PARENT = "919822222222"
SCAM = "Your electricity will be disconnected tonight. Call officer 9876543210 immediately"


def wa_payload(phone, text, msg_id, name="Test"):
    return {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "contacts": [{"wa_id": phone, "profile": {"name": name}}],
                            "messages": [{"id": msg_id, "from": phone, "type": "text", "text": {"body": text}}],
                        }
                    }
                ]
            }
        ]
    }


def bot(api, phone, text):
    r = api.post("/api/dev/simulate", json={"phone": phone, "text": text})
    assert r.status_code == 200
    return r.json()["sent"]


def login_via_whatsapp(api, phone):
    sent = bot(api, phone, "DASHBOARD")
    token = re.search(r"#token=([\w-]+)", sent[0]["text"]).group(1)
    r = api.post("/api/auth/exchange", json={"token": token})
    assert r.status_code == 200
    return token


def invite_and_join(api, relation="Aai"):
    code = api.post("/api/invites", json={"relation": relation}).json()["code"]
    sent = bot(api, PARENT, f"JOIN {code}")
    assert "protected" in sent[0]["text"]
    return code


def test_full_family_flow(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)

    sent = bot(api, PARENT, SCAM)
    assert "HIGH RISK" in sent[0]["text"]
    # guardian messaged the bot recently, so a free-form alert is allowed
    alert_msg = sent[1]
    assert alert_msg["to"] == GUARDIAN and "Aai" in alert_msg["text"]

    ov = api.get("/api/overview").json()
    assert ov["members"][0]["name"] == "Aai"
    assert ov["members"][0]["high_7d"] == 1
    assert len(ov["open_alerts"]) == 1
    alert = ov["open_alerts"][0]
    assert alert["check"]["snippet"] is None  # parent hasn't agreed to share message text

    r = api.post(f"/api/alerts/{alert['id']}/handle", json={"note": "Called Aai, she didn't pay"})
    assert r.json()["handled_at"]
    assert api.get("/api/overview").json()["open_alerts"] == []


def test_low_risk_does_not_alert(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    sent = bot(api, PARENT, "Ganpati aarti at 7 pm, bring prasad")
    assert len(sent) == 1
    assert db.query(Alert).count() == 0


def test_medium_threshold(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    api.patch("/api/family", json={"alert_min_risk": "medium"})
    bot(api, PARENT, "Your FedEx parcel is held at customs. Press 1 to speak to officer")
    assert db.query(Alert).count() == 1


def test_snippets_need_parent_consent(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    bot(api, PARENT, "SHARE MESSAGES")
    bot(api, PARENT, SCAM)
    m = api.get("/api/overview").json()["members"][0]
    checks = api.get(f"/api/members/{m['membership_id']}/checks").json()["checks"]
    assert checks[0]["snippet"] and "9876543210" not in checks[0]["snippet"]


def test_parent_can_stop_sharing(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    bot(api, PARENT, "STOP SHARING")
    bot(api, PARENT, SCAM)
    assert db.query(Alert).count() == 0
    assert api.get("/api/overview").json()["members"] == []


def test_login_link_works_once(api):
    token = login_via_whatsapp(api, GUARDIAN)
    api.cookies.clear()
    assert api.post("/api/auth/exchange", json={"token": token}).status_code == 401
    assert api.get("/api/me").status_code == 401


def test_invite_codes(api):
    login_via_whatsapp(api, GUARDIAN)
    code = api.post("/api/invites", json={"relation": "Baba"}).json()["code"]
    assert "own family code" in bot(api, GUARDIAN, f"JOIN {code}")[0]["text"]
    bot(api, PARENT, f"JOIN {code}")
    assert "wrong or has expired" in bot(api, "919833333333", f"JOIN {code}")[0]["text"]


def test_guardian_cannot_see_other_families(api):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    bot(api, PARENT, SCAM)
    alert_id = api.get("/api/overview").json()["open_alerts"][0]["id"]
    api.cookies.clear()
    login_via_whatsapp(api, "919844444444")
    assert api.get(f"/api/alerts/{alert_id}").status_code == 404


def test_csrf_header_required(api):
    login_via_whatsapp(api, GUARDIAN)
    r = api.post("/api/invites", json={}, headers={"X-Requested-With": ""})
    assert r.status_code == 403


def test_language_and_marathi_reply(api):
    bot(api, PARENT, "MARATHI")
    assert "जास्त धोका" in bot(api, PARENT, SCAM)[0]["text"]


def test_webhook_signature_and_dedupe(api, db, monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "wa_app_secret", "test-secret")
    body = json.dumps(wa_payload(PARENT, SCAM, "wamid.1")).encode()
    bad = api.post("/webhooks/whatsapp", content=body, headers={"x-hub-signature-256": "sha256=bad"})
    assert bad.status_code == 401
    sig = "sha256=" + hmac.new(b"test-secret", body, hashlib.sha256).hexdigest()
    for _ in range(2):  # Meta retries; must run once
        assert api.post("/webhooks/whatsapp", content=body, headers={"x-hub-signature-256": sig}).status_code == 200
    assert db.query(Check).count() == 1
    assert len(wa.OUTBOX) == 1


def test_webhook_verify(api, monkeypatch):
    monkeypatch.setattr(get_settings(), "wa_verify_token", "vt")
    r = api.get("/webhooks/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "vt", "hub.challenge": "42"})
    assert r.text == "42"
    assert api.get("/webhooks/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "no"}).status_code == 403


def test_template_alert_when_guardian_inactive(api, db):
    from datetime import UTC, datetime, timedelta

    from app.models import User

    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    g = db.query(User).filter_by(phone=GUARDIAN).one()
    g.last_inbound_at = datetime.now(UTC) - timedelta(days=2)
    db.commit()
    sent = bot(api, PARENT, SCAM)
    assert sent[1]["template"] == get_settings().wa_alert_template


def test_seed_and_overview(api):
    assert api.post("/api/dev/seed").status_code == 200
    ov = api.get("/api/overview").json()
    assert len(ov["members"]) == 2
    assert ov["stats"]["flagged_7d"] >= 4
    assert len(ov["stats"]["by_day"]) == 7


def test_remove_member(api, db):
    login_via_whatsapp(api, GUARDIAN)
    invite_and_join(api)
    mid = api.get("/api/overview").json()["members"][0]["membership_id"]
    assert api.delete(f"/api/members/{mid}").status_code == 200
    assert db.get(Membership, mid).active is False
