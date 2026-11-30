"""JSON API for the guardian dashboard."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import messages as M
from ..auth import aware, clear_session, current_user, exchange_token, require_csrf, set_session
from ..config import get_settings
from ..db import get_db
from ..models import Alert, Check, Family, Invite, Membership, User
from ..services import create_invite, ensure_family, guardian_family, mask_phone

router = APIRouter(prefix="/api", dependencies=[Depends(require_csrf)])


# ---------- helpers ----------


def _family(db: Session, user: User) -> Family:
    fam = guardian_family(db, user)
    if fam is None:
        raise HTTPException(404, "No family yet. Send FAMILY to ScamSaathi on WhatsApp.")
    return fam


def _iso(dt: datetime | None) -> str | None:
    return aware(dt).isoformat() if dt else None


def _protected(db: Session, fam: Family) -> list[Membership]:
    return db.scalars(
        select(Membership)
        .where(Membership.family_id == fam.id, Membership.role == "protected", Membership.active)
        .order_by(Membership.joined_at)
    ).all()


def _member_name(m: Membership) -> str:
    return m.relation or m.user.name or mask_phone(m.user.phone)


def _check_json(c: Check, lang: str, show_snippet: bool) -> dict:
    return {
        "id": c.id,
        "risk": c.risk,
        "category": c.category,
        "category_label": M.label(M.CATEGORY, c.category, lang),
        "reasons": [{"code": r, "text": M.label(M.REASON, r, lang)} for r in c.reasons if r in M.REASON],
        "domains": c.domains,
        "snippet": c.snippet if show_snippet else None,
        "source": c.source,
        "ai_used": c.ai_used,
        "created_at": _iso(c.created_at),
    }


def _alert_json(db: Session, a: Alert, lang: str) -> dict:
    chk = a.check
    m = db.scalar(select(Membership).where(Membership.family_id == a.family_id, Membership.user_id == chk.user_id))
    return {
        "id": a.id,
        "member": {
            "membership_id": m.id if m else None,
            "name": _member_name(m) if m else "Family member",
            "phone": m.user.phone if m else None,
        },
        "check": _check_json(chk, lang, bool(m and m.share_snippets)),
        "whatsapp_sent": a.whatsapp_sent,
        "handled_at": _iso(a.handled_at),
        "note": a.note,
        "created_at": _iso(a.created_at),
    }


# ---------- auth ----------


class TokenIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)


@router.post("/auth/exchange")
def auth_exchange(body: TokenIn, response: Response, db: Session = Depends(get_db)):
    user = exchange_token(db, body.token)
    if user is None:
        raise HTTPException(
            401, "This login link has expired or was already used. Send DASHBOARD on WhatsApp for a new one."
        )
    ensure_family(db, user)
    set_session(response, user)
    return {"ok": True}


@router.post("/auth/logout")
def auth_logout(response: Response):
    clear_session(response)
    return {"ok": True}


# ---------- me & family ----------


@router.get("/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    fam = _family(db, user)
    return {
        "id": user.id,
        "name": user.name,
        "phone": mask_phone(user.phone),
        "language": user.language,
        "plan": user.plan,
        "family": {"id": fam.id, "alert_min_risk": fam.alert_min_risk},
        "bot_number": get_settings().wa_bot_number,
    }


class MeIn(BaseModel):
    name: str | None = Field(default=None, max_length=80)
    language: Literal["en", "hi", "mr"] | None = None


@router.patch("/me")
def update_me(body: MeIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.name is not None:
        user.name = body.name.strip() or None
    if body.language:
        user.language = body.language
    db.commit()
    return {"ok": True}


class FamilyIn(BaseModel):
    alert_min_risk: Literal["high", "medium"]


@router.patch("/family")
def update_family(body: FamilyIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fam = _family(db, user)
    fam.alert_min_risk = body.alert_min_risk
    db.commit()
    return {"ok": True}


@router.get("/overview")
def overview(user: User = Depends(current_user), db: Session = Depends(get_db)):
    fam = _family(db, user)
    lang = user.language
    now = datetime.now(UTC)
    week_ago = now - timedelta(days=7)
    members = _protected(db, fam)
    ids = [m.user_id for m in members]

    checks = db.scalars(select(Check).where(Check.user_id.in_(ids), Check.created_at >= week_ago)).all() if ids else []
    open_alerts = db.scalars(
        select(Alert)
        .where(Alert.family_id == fam.id, Alert.guardian_id == user.id, Alert.handled_at.is_(None))
        .order_by(Alert.created_at.desc())
        .limit(20)
    ).all()

    by_member = {m.user_id: {"checks": 0, "high": 0, "medium": 0, "last": None} for m in members}
    days = {(now - timedelta(days=i)).date().isoformat(): {"checks": 0, "flagged": 0} for i in range(6, -1, -1)}
    cats: Counter = Counter()
    for c in checks:
        b = by_member[c.user_id]
        b["checks"] += 1
        if c.risk in ("high", "medium"):
            b[c.risk] += 1
            cats[c.category] += 1
        created = aware(c.created_at)
        b["last"] = max(filter(None, [b["last"], created]))
        d = days.get(created.date().isoformat())
        if d:
            d["checks"] += 1
            d["flagged"] += c.risk != "low"

    last_any = {}
    for m in members:
        last = db.scalar(
            select(Check.created_at).where(Check.user_id == m.user_id).order_by(Check.created_at.desc()).limit(1)
        )
        last_any[m.user_id] = _iso(last)

    open_by_user = Counter(a.check.user_id for a in open_alerts)
    top = cats.most_common(1)
    invites = db.scalars(
        select(Invite)
        .where(Invite.family_id == fam.id, Invite.used_at.is_(None), Invite.expires_at > now)
        .order_by(Invite.id.desc())
    ).all()

    return {
        "members": [
            {
                "membership_id": m.id,
                "name": _member_name(m),
                "relation": m.relation,
                "phone": mask_phone(m.user.phone),
                "call": "+" + m.user.phone,
                "share_snippets": m.share_snippets,
                "joined_at": _iso(m.joined_at),
                "last_check_at": last_any[m.user_id],
                "checks_7d": by_member[m.user_id]["checks"],
                "high_7d": by_member[m.user_id]["high"],
                "medium_7d": by_member[m.user_id]["medium"],
                "open_alerts": open_by_user.get(m.user_id, 0),
            }
            for m in members
        ],
        "stats": {
            "checks_7d": len(checks),
            "flagged_7d": sum(1 for c in checks if c.risk != "low"),
            "high_7d": sum(1 for c in checks if c.risk == "high"),
            "top_category": {"code": top[0][0], "label": M.label(M.CATEGORY, top[0][0], lang), "count": top[0][1]}
            if top
            else None,
            "by_day": [{"date": k, **v} for k, v in days.items()],
        },
        "open_alerts": [_alert_json(db, a, lang) for a in open_alerts],
        "pending_invites": [_invite_json(i) for i in invites],
    }


# ---------- members ----------


def _membership(db: Session, fam: Family, membership_id: int) -> Membership:
    m = db.get(Membership, membership_id)
    if m is None or m.family_id != fam.id or m.role != "protected":
        raise HTTPException(404, "Family member not found.")
    return m


@router.get("/members/{membership_id}/checks")
def member_checks(
    membership_id: int,
    risk: Literal["all", "high", "medium", "low", "flagged"] = "all",
    limit: int = Query(50, ge=1, le=200),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    fam = _family(db, user)
    m = _membership(db, fam, membership_id)
    q = select(Check).where(Check.user_id == m.user_id)
    if risk == "flagged":
        q = q.where(Check.risk != "low")
    elif risk != "all":
        q = q.where(Check.risk == risk)
    # Guardians only see checks made after the member joined this family.
    q = q.where(Check.created_at >= m.joined_at).order_by(Check.created_at.desc()).limit(limit)
    return {
        "member": {
            "membership_id": m.id,
            "name": _member_name(m),
            "phone": mask_phone(m.user.phone),
            "call": "+" + m.user.phone,
            "share_snippets": m.share_snippets,
        },
        "checks": [_check_json(c, user.language, m.share_snippets) for c in db.scalars(q)],
    }


class MemberIn(BaseModel):
    relation: str = Field(min_length=1, max_length=40)


@router.patch("/members/{membership_id}")
def update_member(
    membership_id: int, body: MemberIn, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    m = _membership(db, _family(db, user), membership_id)
    m.relation = body.relation.strip()
    db.commit()
    return {"ok": True}


@router.delete("/members/{membership_id}")
def remove_member(membership_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    m = _membership(db, _family(db, user), membership_id)
    m.active = False
    db.commit()
    return {"ok": True}


# ---------- alerts ----------


def _alert(db: Session, user: User, alert_id: int) -> Alert:
    a = db.get(Alert, alert_id)
    if a is None or a.guardian_id != user.id:
        raise HTTPException(404, "Alert not found.")
    return a


@router.get("/alerts")
def list_alerts(
    status: Literal["open", "all"] = "all", user: User = Depends(current_user), db: Session = Depends(get_db)
):
    q = select(Alert).where(Alert.guardian_id == user.id)
    if status == "open":
        q = q.where(Alert.handled_at.is_(None))
    return {
        "alerts": [
            _alert_json(db, a, user.language) for a in db.scalars(q.order_by(Alert.created_at.desc()).limit(100))
        ]
    }


@router.get("/alerts/{alert_id}")
def get_alert(alert_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _alert_json(db, _alert(db, user, alert_id), user.language)


class HandleIn(BaseModel):
    note: str | None = Field(default=None, max_length=280)


@router.post("/alerts/{alert_id}/handle")
def handle_alert(alert_id: int, body: HandleIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _alert(db, user, alert_id)
    a.handled_at = datetime.now(UTC)
    a.note = (body.note or "").strip() or None
    db.commit()
    return _alert_json(db, a, user.language)


# ---------- invites ----------


def _invite_json(inv: Invite) -> dict:
    s = get_settings()
    text = f"JOIN {inv.code}"
    return {
        "code": inv.code,
        "relation": inv.relation,
        "expires_at": _iso(inv.expires_at),
        "join_text": text,
        "wa_link": f"https://wa.me/{s.wa_bot_number}?text={quote(text)}",
    }


class InviteIn(BaseModel):
    relation: str | None = Field(default=None, max_length=40)


@router.post("/invites")
def new_invite(body: InviteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fam = _family(db, user)
    if len(_protected(db, fam)) >= 5:
        raise HTTPException(400, "A family can protect up to 5 people.")
    return _invite_json(create_invite(db, fam, user, body.relation))


@router.delete("/invites/{code}")
def cancel_invite(code: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fam = _family(db, user)
    inv = db.scalar(
        select(Invite).where(Invite.code == code.upper(), Invite.family_id == fam.id, Invite.used_at.is_(None))
    )
    if inv is None:
        raise HTTPException(404, "Invite not found.")
    db.delete(inv)
    db.commit()
    return {"ok": True}
