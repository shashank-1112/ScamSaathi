"""Link checks that need no network call: shorteners, raw IPs, lookalike brands, risky TLDs."""

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "cutt.ly",
    "rb.gy",
    "is.gd",
    "t.ly",
    "shorturl.at",
    "tiny.cc",
    "ow.ly",
    "goo.su",
    "rebrand.ly",
    "s.id",
    "short.gy",
    "v.gd",
    "t.co",
    "wa.link",
}

# A link is: anything with http(s):// or www., a known shortener written bare ("bit.ly/abc",
# whose endings like .ly or .gd aren't in the generic list), or a bare domain with a common ending.
_BARE_SHORTENER = "|".join(re.escape(s) for s in sorted(SHORTENERS, key=len, reverse=True))
URL_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"']+"
    rf"|(?<![\w.-])(?:{_BARE_SHORTENER})(?:/[^\s<>\"']*)?(?![\w-]|\.\w)"
    r"|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|in|net|org|xyz|top|club|online|site|info|live|link|click|icu|buzz|shop|vip|co)\b(?:/[^\s<>\"']*)?",
    re.IGNORECASE,
)

RISKY_TLDS = {
    "xyz",
    "top",
    "club",
    "online",
    "site",
    "info",
    "live",
    "link",
    "click",
    "icu",
    "buzz",
    "shop",
    "vip",
    "rest",
    "cfd",
    "sbs",
}

# Official domains. A link on one of these (or a subdomain) is trusted for the brand check.
OFFICIAL = {
    "sbi": ("sbi.co.in", "onlinesbi.sbi", "sbi.bank.in"),
    "hdfc": ("hdfcbank.com", "hdfc.bank.in"),
    "icici": ("icicibank.com", "icici.bank.in"),
    "axis": ("axisbank.com", "axis.bank.in"),
    "kotak": ("kotak.com", "kotak.bank.in"),
    "paytm": ("paytm.com",),
    "phonepe": ("phonepe.com",),
    "amazon": ("amazon.in", "amazon.com"),
    "flipkart": ("flipkart.com",),
    "indiapost": ("indiapost.gov.in",),
    "incometax": ("incometax.gov.in",),
    "uidai": ("uidai.gov.in",),
    "aadhaar": ("uidai.gov.in",),
    "npci": ("npci.org.in",),
    "irctc": ("irctc.co.in",),
    "mahadiscom": ("mahadiscom.in",),
    "mahavitaran": ("mahadiscom.in",),
    "parivahan": ("parivahan.gov.in",),
    "echallan": ("echallan.parivahan.gov.in",),
    "lic": ("licindia.in",),
}
GOV_SUFFIXES = (".gov.in", ".nic.in")


@dataclass
class UrlFindings:
    domains: list[str] = field(default_factory=list)
    reasons: set[str] = field(default_factory=set)
    score: int = 0
    official_only: bool = False  # every link is on an official domain


def _host(raw: str) -> str:
    if not raw.lower().startswith(("http://", "https://")):
        raw = "http://" + raw
    try:
        host = urlsplit(raw).hostname or ""
    except ValueError:
        return ""
    return host.lower().strip(".")


def _on(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


NOT_BRANDS = ("amazonaws.com",)  # cloud hosting, not the shop


def _mentions_brand(host: str) -> bool:
    """True when a non-official host borrows a brand name, e.g. sbi-kyc-update.xyz."""
    if any(_on(host, d) for d in NOT_BRANDS):
        return False
    labels = re.split(r"[.-]", host)
    compact = "".join(labels)
    for brand in OFFICIAL:
        if len(brand) <= 4:
            # Short names ("sbi", "lic") only count at the start of a label, so "public" is fine.
            if any(label.startswith(brand) for label in labels):
                return True
        elif brand in compact:
            return True
    return False


def is_official(host: str) -> bool:
    if host.endswith(GOV_SUFFIXES):
        return True
    return any(_on(host, d) for doms in OFFICIAL.values() for d in doms)


def analyse(text: str) -> UrlFindings:
    f = UrlFindings()
    raws = URL_RE.findall(text)
    official_count = 0
    for raw in raws:
        host = _host(raw)
        if not host or host in f.domains:
            continue
        f.domains.append(host)

        if is_official(host):
            official_count += 1
            continue

        if raw.lower().startswith("http://"):
            f.reasons.add("link_not_secure")
            f.score += 5
        if host in SHORTENERS:
            f.reasons.add("link_shortened")
            f.score += 20
        try:
            ipaddress.ip_address(host)
            f.reasons.add("link_raw_ip")
            f.score += 35
        except ValueError:
            pass
        if host.startswith("xn--") or ".xn--" in host:
            f.reasons.add("link_lookalike_letters")
            f.score += 35
        tld = host.rsplit(".", 1)[-1]
        if tld in RISKY_TLDS:
            f.reasons.add("link_risky_ending")
            f.score += 20
        if "@" in raw.split("//", 1)[-1].split("/", 1)[0]:
            f.reasons.add("link_hidden_target")
            f.score += 30
        if _mentions_brand(host):
            f.reasons.add("link_fake_brand")
            f.score += 45
        if host.count("-") >= 3 or sum(c.isdigit() for c in host) >= 5:
            f.reasons.add("link_odd_name")
            f.score += 10

    f.official_only = bool(f.domains) and official_count == len(f.domains)
    f.score = min(f.score, 70)
    return f
