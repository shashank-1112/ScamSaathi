"""Passwordless login.

The guardian sends DASHBOARD to the bot and receives a one-time link. The
dashboard exchanges the token for an HttpOnly session cookie. No SMS OTP, so
login costs nothing. The token travels in the URL fragment (#token=...) so it
never reaches server or proxy logs.
"""

import hashlib
import hmac
import secrets
import time
from datetime import UTC, datetime, timedelta

from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import get_settings
from .db import get_db
from .models import LoginToken, User

COOKIE = "ss_session"
CSRF_HEADER = "x-requested-with"


def aware(dt: datetime | None) -> datetime | None:
    """SQLite returns naive datetimes; treat them as UTC."""
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_login_link(db: Session, user: User) -> str:
    s = get_settings()
    raw = secrets.token_urlsafe(32)
    db.add(
        LoginToken(
            token_hash=_hash(raw),
            user_id=user.id,
            expires_at=datetime.now(UTC) + timedelta(minutes=s.login_link_minutes),
        )
    )
    db.commit()
    return f"{s.app_base_url.rstrip('/')}/login#token={raw}"


def exchange_token(db: Session, raw: str) -> User | None:
    row = db.scalar(select(LoginToken).where(LoginToken.token_hash == _hash(raw or "")))
    now = datetime.now(UTC)
    if row is None or row.used_at is not None or aware(row.expires_at) < now:
        return None
    row.used_at = now
    db.commit()
    return db.get(User, row.user_id)


def _sign(payload: str) -> str:
    key = get_settings().secret_key.encode()
    return hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()


def set_session(resp: Response, user: User) -> None:
    s = get_settings()
    exp = int(time.time()) + s.session_days * 86400
    payload = f"{user.id}.{exp}"
    resp.set_cookie(
        COOKIE,
        f"{payload}.{_sign(payload)}",
        max_age=s.session_days * 86400,
        httponly=True,
        secure=not s.is_dev,
        samesite="lax",
        path="/",
    )


def clear_session(resp: Response) -> None:
    resp.delete_cookie(COOKIE, path="/")


def _user_id_from_cookie(value: str | None) -> int | None:
    if not value or value.count(".") != 2:
        return None
    uid, exp, sig = value.split(".")
    if not hmac.compare_digest(sig, _sign(f"{uid}.{exp}")):
        return None
    if not exp.isdigit() or int(exp) < time.time():
        return None
    return int(uid) if uid.isdigit() else None


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    uid = _user_id_from_cookie(request.cookies.get(COOKIE))
    user = db.get(User, uid) if uid else None
    if user is None:
        raise HTTPException(401, "Please log in again from the link on WhatsApp.")
    return user


def require_csrf(request: Request) -> None:
    """Cookie + SameSite=Lax already blocks most cross-site writes; a custom header blocks the rest."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.headers.get(CSRF_HEADER) != "scamsaathi":
        raise HTTPException(403, "Missing request header.")
