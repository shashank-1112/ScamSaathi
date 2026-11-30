"""Business logic shared by the WhatsApp webhook, the dashboard API and tests."""

import re
import secrets
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import messages as M
from .auth import aware, create_login_link
from .config import get_settings
from .detection import ai
from .detection.engine import RISK_ORDER, check_text, merge_ai
from .models import Alert, Check, Family, Invite, Membership, User
from .redact import redact

PAID_DAILY_AI_CHECKS = 50
_INVITE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O/1/I/L confusion
_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
_MARATHI_HINTS = re.compile(r"आहे|नाही|तुमच|करा|आणि|मला|झाले|ळ")


# ---------- users & families ----------


def normalise_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 10:
        digits = "91" + digits
    return digits


def mask_phone(phone: str) -> str:
    return f"+{phone[:2]} {phone[2:4]}XXXXXX{phone[-2:]}" if len(phone) >= 12 else phone


def get_or_create_user(db: Session, phone: str, name: str | None = None) -> User:
    phone = normalise_phone(phone)
    user = db.scalar(select(User).where(User.phone == phone))
    if user is None:
        user = User(phone=phone, name=name)
        db.add(user)
        db.commit()
    elif name and not user.name:
        user.name = name
        db.commit()
    return user


def owned_family(db: Session, user: User) -> Family | None:
    return db.scalar(select(Family).where(Family.owner_id == user.id))


def ensure_family(db: Session, user: User) -> Family:
    fam = owned_family(db, user)
    if fam is None:
        fam = Family(owner_id=user.id)
        db.add(fam)
        db.flush()
        db.add(Membership(family_id=fam.id, user_id=user.id, role="guardian", relation=None))
        db.commit()
    return fam


def guardian_family(db: Session, user: User) -> Family | None:
    """The family this user can manage on the dashboard."""
    return db.scalar(
        select(Family)
        .join(Membership)
        .where(Membership.user_id == user.id, Membership.role == "guardian", Membership.active)
    )


def create_invite(db: Session, family: Family, guardian: User, relation: str | None) -> Invite:
    s = get_settings()
    for _ in range(5):
        code = "".join(secrets.choice(_INVITE_ALPHABET) for _ in range(6))
        if not db.scalar(select(Invite).where(Invite.code == code)):
            break
    inv = Invite(
        code=code,
        family_id=family.id,
        relation=(relation or "").strip()[:40] or None,
        created_by=guardian.id,
        expires_at=datetime.now(UTC) + timedelta(days=s.invite_days),
    )
    db.add(inv)
    db.commit()
    return inv


def join_with_code(db: Session, user: User, code: str) -> tuple[str, Family | None]:
    """Returns ("joined" | "invalid" | "self", family)."""
    inv = db.scalar(select(Invite).where(Invite.code == code.strip().upper()))
    if inv is None or inv.used_at is not None or aware(inv.expires_at) < datetime.now(UTC):
        return "invalid", None
    fam = db.get(Family, inv.family_id)
    if fam.owner_id == user.id:
        return "self", fam
    m = db.scalar(select(Membership).where(Membership.family_id == fam.id, Membership.user_id == user.id))
    if m is None:
        m = Membership(family_id=fam.id, user_id=user.id, role="protected")
        db.add(m)
    m.active = True
    m.role = "protected" if m.role != "guardian" else m.role
    m.relation = inv.relation or m.relation
    inv.used_by, inv.used_at = user.id, datetime.now(UTC)
    db.commit()
    return "joined", fam


def leave_families(db: Session, user: User) -> int:
    rows = db.scalars(
        select(Membership).where(Membership.user_id == user.id, Membership.role == "protected", Membership.active)
    ).all()
    for m in rows:
        m.active = False
    db.commit()
    return len(rows)


def has_family_plan(db: Session, user: User) -> bool:
    if user.plan == "family":
        return True
    owners = db.scalars(
        select(User)
        .join(Family, Family.owner_id == User.id)
        .join(Membership, Membership.family_id == Family.id)
        .where(Membership.user_id == user.id, Membership.active)
    ).all()
    return any(o.plan == "family" for o in owners)


# ---------- checks ----------


def ai_checks_today(db: Session, user: User) -> int:
    start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    return (
        db.scalar(
            select(func.count(Check.id)).where(Check.user_id == user.id, Check.ai_used, Check.created_at >= start)
        )
        or 0
    )


def ai_allowance(db: Session, user: User) -> int:
    return PAID_DAILY_AI_CHECKS if has_family_plan(db, user) else get_settings().free_daily_ai_checks


@dataclass
class CheckResult:
    check: Check | None
    reply: str
    alerts: list[tuple[Alert, User]] = field(default_factory=list)


def run_check(
    db: Session, user: User, text: str | None = None, image: bytes | None = None, mime: str = "image/jpeg"
) -> CheckResult:
    lang = user.language
    can_use_ai = ai_checks_today(db, user) < ai_allowance(db, user)

    if image is not None:
        # An empty image means the download failed; fall back to the caption if there is one.
        opinion = ai.ask(text=text, image=image, mime=mime) if (can_use_ai and image) else None
        if opinion is None:
            if not text:
                return CheckResult(None, M.t("image_no_ai", lang))
            verdict = check_text(text)
        else:
            body = " ".join(filter(None, [text, opinion["text"]]))
            verdict = merge_ai(check_text(body), opinion)
            text = body
        source = "image"
    else:
        verdict = check_text(text or "")
        if verdict.uncertain and can_use_ai:
            verdict = merge_ai(verdict, ai.ask(text=text))
        source = "text"

    chk = Check(
        user_id=user.id,
        source=source,
        risk=verdict.risk,
        score=verdict.score,
        category=verdict.category,
        reasons=verdict.reasons,
        domains=verdict.domains[:10],
        snippet=redact(text or ""),
        ai_used=verdict.ai_used,
    )
    db.add(chk)
    db.commit()

    rules_only_note = (not can_use_ai) and (image is not None or verdict.uncertain)
    reply = M.verdict_reply(verdict, lang, rules_only_note=rules_only_note)
    return CheckResult(chk, reply, raise_alerts(db, chk, user))


def raise_alerts(db: Session, chk: Check, member: User) -> list[tuple[Alert, User]]:
    out = []
    memberships = db.scalars(
        select(Membership).where(Membership.user_id == member.id, Membership.role == "protected", Membership.active)
    ).all()
    for m in memberships:
        fam = db.get(Family, m.family_id)
        if RISK_ORDER[chk.risk] < RISK_ORDER[fam.alert_min_risk]:
            continue
        guardians = db.scalars(
            select(User)
            .join(Membership)
            .where(Membership.family_id == fam.id, Membership.role == "guardian", Membership.active)
        ).all()
        for g in guardians:
            alert = Alert(check_id=chk.id, family_id=fam.id, guardian_id=g.id)
            db.add(alert)
            out.append((alert, g))
    db.commit()
    return out


def member_display_name(db: Session, member: User, family_id: int) -> str:
    m = db.scalar(select(Membership).where(Membership.family_id == family_id, Membership.user_id == member.id))
    return (m.relation if m and m.relation else None) or member.name or mask_phone(member.phone)


# ---------- inbound bot messages ----------


@dataclass
class Outgoing:
    to: str
    text: str | None = None
    template: str | None = None
    params: list[str] = field(default_factory=list)
    alert_id: int | None = None


LANG_WORDS = {
    "english": "en",
    "hindi": "hi",
    "हिंदी": "hi",
    "हिन्दी": "hi",
    "marathi": "mr",
    "मराठी": "mr",
}


def guess_language(text: str) -> str | None:
    if not _DEVANAGARI.search(text or ""):
        return None
    return "mr" if _MARATHI_HINTS.search(text) else "hi"


def handle_inbound(
    db: Session,
    phone: str,
    text: str | None,
    name: str | None = None,
    image: bytes | None = None,
    mime: str = "image/jpeg",
    kind: str = "text",
) -> list[Outgoing]:
    s = get_settings()
    is_new = db.scalar(select(User).where(User.phone == normalise_phone(phone))) is None
    user = get_or_create_user(db, phone, name)
    user.last_inbound_at = datetime.now(UTC)
    if is_new and (g := guess_language(text or "")):
        user.language = g
    db.commit()

    lang = user.language
    msg = (text or "").strip()
    cmd = msg.lower()
    out: list[Outgoing] = []
    reply = lambda body: out.append(Outgoing(to=user.phone, text=body))  # noqa: E731

    if kind not in ("text", "image"):
        reply(M.t("unsupported", lang))
        return out

    if kind == "text":
        if cmd in ("hi", "hello", "start", "help", "namaste", "नमस्ते", "नमस्कार", "menu"):
            reply(M.t("welcome", lang))
            return out
        if cmd in LANG_WORDS:
            user.language = LANG_WORDS[cmd]
            db.commit()
            reply(M.t("language_set", user.language))
            return out
        if cmd in ("language", "भाषा"):
            reply(M.t("language_menu", lang))
            return out
        if cmd in ("family", "protect", "परिवार", "कुटुंब"):
            ensure_family(db, user)
            reply(M.t("family_start", lang, link=create_login_link(db, user), minutes=s.login_link_minutes))
            return out
        if cmd in ("dashboard", "login", "डैशबोर्ड", "डॅशबोर्ड"):
            ensure_family(db, user)
            reply(M.t("dashboard_link", lang, link=create_login_link(db, user), minutes=s.login_link_minutes))
            return out
        if cmd in ("share messages", "hide messages"):
            share = cmd == "share messages"
            for m in db.scalars(
                select(Membership).where(
                    Membership.user_id == user.id, Membership.role == "protected", Membership.active
                )
            ):
                m.share_snippets = share
            db.commit()
            reply(M.t("share_on" if share else "share_off", lang))
            return out
        if cmd in ("stop sharing", "stop", "leave"):
            leave_families(db, user)
            reply(M.t("left", lang))
            return out
        join = re.fullmatch(r"(?:join|जुड़ें|जोडा)\s+([A-Za-z0-9]{6})", msg, re.IGNORECASE)
        if join:
            status, fam = join_with_code(db, user, join.group(1))
            if status == "invalid":
                reply(M.t("join_failed", lang))
            elif status == "self":
                reply(M.t("join_self", lang))
            else:
                owner = db.get(User, fam.owner_id)
                reply(
                    M.t(
                        "joined",
                        lang,
                        guardian=owner.name or mask_phone(owner.phone),
                        share_note=M.t("share_verdict_only", lang),
                    )
                )
            return out

    result = run_check(db, user, text=msg or None, image=image, mime=mime)
    reply(result.reply)

    for alert, guardian in result.alerts:
        out.append(guardian_alert(db, alert, guardian, user, result.check))
    return out


def guardian_alert(db: Session, alert: Alert, guardian: User, member: User, chk: Check) -> Outgoing:
    s = get_settings()
    glang = guardian.language
    who = member_display_name(db, member, alert.family_id)
    category = M.label(M.CATEGORY, chk.category, glang)
    link = f"{s.app_base_url.rstrip('/')}/alerts/{alert.id}"
    last = aware(guardian.last_inbound_at)
    # Free-form text is only allowed within 24h of the guardian's last message; otherwise use the approved template.
    if last and datetime.now(UTC) - last < timedelta(hours=23, minutes=30):
        body = M.t(
            "guardian_alert", glang, member=who, risk=M.t(f"risk_word_{chk.risk}", glang), category=category, link=link
        )
        return Outgoing(to=guardian.phone, text=body, alert_id=alert.id)
    return Outgoing(to=guardian.phone, template=s.wa_alert_template, params=[who, category, link], alert_id=alert.id)


def cleanup(db: Session) -> dict:
    """Clear stored snippets after RETENTION_DAYS. Run daily from Cloud Scheduler."""
    from .models import LoginToken, ProcessedMessage

    s = get_settings()
    now = datetime.now(UTC)
    cutoff = now - timedelta(days=s.retention_days)
    snippets = 0
    for chk in db.scalars(select(Check).where(Check.created_at < cutoff, Check.snippet.is_not(None))):
        chk.snippet = None
        snippets += 1
    tokens = db.query(LoginToken).filter(LoginToken.expires_at < now - timedelta(days=1)).delete()
    processed = db.query(ProcessedMessage).filter(ProcessedMessage.created_at < now - timedelta(days=7)).delete()
    db.commit()
    return {"snippets_cleared": snippets, "tokens_deleted": tokens, "processed_deleted": processed}
