"""Combines rule patterns, link checks and (optionally) the AI into one verdict.

Safety rules:
- The AI can raise the risk but never lower a HIGH found by the rules.
- There is no "safe" verdict. LOW means no known scam signs were found.
"""

from dataclasses import dataclass, field

from . import patterns as P
from .urls import analyse as analyse_urls

RISK_ORDER = {"low": 0, "medium": 1, "high": 2}
HIGH_AT = 60
MEDIUM_AT = 30


@dataclass
class Verdict:
    risk: str
    score: int
    category: str
    reasons: list[str] = field(default_factory=list)
    domains: list[str] = field(default_factory=list)
    ai_used: bool = False

    @property
    def uncertain(self) -> bool:
        """Worth a second opinion from the AI."""
        return 15 <= self.score < HIGH_AT


def risk_for(score: int) -> str:
    if score >= HIGH_AT:
        return "high"
    if score >= MEDIUM_AT:
        return "medium"
    return "low"


def max_risk(a: str, b: str) -> str:
    return a if RISK_ORDER[a] >= RISK_ORDER[b] else b


def check_text(text: str) -> Verdict:
    text = (text or "").strip()
    score = 0
    reasons: list[str] = []
    category = "unknown"
    best_weight = 0

    for pat in P.PATTERNS:
        if pat.matches(text):
            reasons.append(pat.code)
            # The strongest pattern sets the score base; others add a little.
            if pat.weight > best_weight:
                score += pat.weight - best_weight + (10 if best_weight else 0)
                best_weight = pat.weight
                category = pat.category
            else:
                score += 10

    urls = analyse_urls(text)
    reasons.extend(sorted(urls.reasons))
    score += urls.score

    if P.APK.search(text):
        reasons.append("apk_download")
        score += 50
        if category == "unknown":
            category = "malicious_app"

    if P.URGENCY.search(text) and score > 0:
        reasons.append("urgency")
        score += 10

    if P.MOBILE_NUMBER.search(text) and best_weight:
        reasons.append("mobile_number_contact")
        score += 10

    if P.MONEY_ASK.search(text) and score > 0 and "sextortion" not in reasons:
        reasons.append("money_request")
        score += 5

    # A hidden or suspicious link + a demand for money + a deadline is the core shape of phishing,
    # whichever brand the message pretends to be ("pay this fine within 48 hours: shorturl.at/x").
    # Without this, such messages only reach MEDIUM unless the AI is on.
    suspicious_link = bool(urls.reasons - {"link_not_secure"})
    if suspicious_link and "money_request" in reasons and "urgency" in reasons:
        score = max(score, HIGH_AT)
        if category == "unknown":
            category = "phishing"

    # A message whose only links are official, with no scam pattern, is less suspicious.
    if urls.official_only and not best_weight:
        score = max(0, score - 10)

    if category == "unknown" and urls.score >= MEDIUM_AT:
        category = "suspicious_link"

    score = min(score, 100)
    return Verdict(risk=risk_for(score), score=score, category=category, reasons=reasons, domains=urls.domains)


def merge_ai(rules: Verdict, ai: dict | None) -> Verdict:
    """Fold a validated AI opinion into the rule verdict."""
    if not ai:
        return rules
    risk = max_risk(rules.risk, ai["risk"])
    score = max(rules.score, {"low": 10, "medium": 45, "high": 75}[ai["risk"]])
    category = rules.category if rules.category != "unknown" else ai["category"]
    reasons = list(dict.fromkeys(rules.reasons + ai["reasons"]))
    return Verdict(risk=risk, score=score, category=category, reasons=reasons, domains=rules.domains, ai_used=True)
