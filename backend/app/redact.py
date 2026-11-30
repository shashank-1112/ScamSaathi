"""Masks personal data before a snippet is stored or shown to a guardian."""

import re

_RULES = [
    (re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"), "[aadhaar]"),
    (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "[pan]"),
    (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[card/account]"),
    (re.compile(r"\b\d{9,18}\b"), "[account]"),
    (re.compile(r"\b[\w.-]+@[a-zA-Z]{2,}(?:\.[a-zA-Z]{2,})?\b"), "[upi/email]"),
    (re.compile(r"(?i)\b(otp|pin|code|password)\b(\D{0,12})\d{4,8}"), r"\1\2[code]"),
    (re.compile(r"(?<!\d)\b\d{4,8}\b(?!\d)"), "[number]"),
]
_MOBILE = re.compile(r"(?<!\d)((?:\+?91[\s-]?)?)([6-9]\d)\d{3}[\s-]?\d{3}(\d{2})(?!\d)")


def redact(text: str, limit: int = 280) -> str:
    out = _MOBILE.sub(lambda m: f"{m.group(1)}{m.group(2)}XXXXXX{m.group(3)}", text or "")
    for rx, repl in _RULES:
        out = rx.sub(repl, out)
    out = re.sub(r"\s+", " ", out).strip()
    return out if len(out) <= limit else out[: limit - 1] + "…"
