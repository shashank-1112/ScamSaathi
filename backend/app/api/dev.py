"""Development helpers. Only mounted when ENV=dev."""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import set_session
from ..db import get_db
from ..models import Check, Membership
from ..services import create_invite, ensure_family, get_or_create_user, handle_inbound, join_with_code
from ..whatsapp import client

router = APIRouter(prefix="/api/dev", tags=["dev"])

DEMO_GUARDIAN = "919800000001"


class LoginIn(BaseModel):
    phone: str = DEMO_GUARDIAN


@router.post("/login")
def dev_login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = get_or_create_user(db, body.phone, name="Demo Guardian")
    ensure_family(db, user)
    set_session(response, user)
    return {"ok": True}


class SimulateIn(BaseModel):
    phone: str
    text: str = Field(max_length=4000)
    name: str | None = None


@router.post("/simulate")
def simulate(body: SimulateIn, db: Session = Depends(get_db)):
    """Pretend a WhatsApp message arrived. Returns what the bot would send."""
    out = handle_inbound(db, body.phone, body.text, name=body.name)
    for o in out:
        client.send(o)
    return {"sent": [o.__dict__ for o in out]}


SAMPLES = [
    (
        "Dear customer your electricity power will be disconnected tonight at 9.30 pm because your previous month bill was not updated. Please immediately contact our electricity officer 9876543210",
        0,
    ),
    (
        "Your SBI account KYC has expired and account will be blocked today. Update now: http://sbi-kyc-update.xyz/login",
        1,
    ),
    (
        "Hi Aai, this is my new number, my phone fell in water. Urgently need 8000 for hospital, please send on this GPay",
        2,
    ),
    (
        "Congratulations! You have won Rs 25,00,000 in KBC lucky draw. Pay processing fee of Rs 12,500 to claim. Contact on WhatsApp",
        3,
    ),
    ("Your parcel from FedEx is held at customs because it contains illegal items. Press 1 to talk to officer", 4),
    ("Ganpati aarti at 7 pm in the society hall, please bring prasad", 4),
    ("Your OTP for login is 482913. Do not share it with anyone. -HDFC Bank", 5),
    ("Part time job: earn ₹3000 per day by liking YouTube videos. Join our Telegram now", 6),
]


@router.post("/seed")
def seed(response: Response, db: Session = Depends(get_db)):
    """Creates a demo family with two parents and a week of checks, then logs you in as the guardian."""
    guardian = get_or_create_user(db, DEMO_GUARDIAN, name="Demo Guardian")
    fam = ensure_family(db, guardian)
    fam.alert_min_risk = "medium"
    parents = []
    for phone, name, relation, share in (
        ("919800000002", "Sunita", "Aai", True),
        ("919800000003", "Prakash", "Baba", False),
    ):
        p = get_or_create_user(db, phone, name=name)
        p.language = "mr"
        inv = create_invite(db, fam, guardian, relation)
        join_with_code(db, p, inv.code)
        m = db.query(Membership).filter_by(family_id=fam.id, user_id=p.id).one()
        m.share_snippets = share
        m.joined_at = datetime.now(UTC) - timedelta(days=10)
        parents.append(p)
    db.commit()

    for i, (text, days_ago) in enumerate(SAMPLES):
        handle_inbound(db, parents[i % 2].phone, text)
        chk = db.query(Check).order_by(Check.id.desc()).first()
        chk.created_at = datetime.now(UTC) - timedelta(days=days_ago, hours=i)
    db.commit()
    set_session(response, guardian)
    return {"ok": True, "guardian": DEMO_GUARDIAN, "parents": [p.phone for p in parents]}
