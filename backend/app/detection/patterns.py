"""Known Indian scam patterns.

Each pattern matches when *every* group finds at least one of its terms.
Terms are regular expressions, matched case-insensitively. Covers English,
Hinglish (Roman script), Hindi and Marathi.

Weights are additive with the other signals in engine.py:
score >= 60 is HIGH, >= 30 is MEDIUM.
"""

import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Pattern:
    code: str  # reason code, also used for localised explanations
    category: str
    weight: int
    groups: tuple[tuple[str, ...], ...]
    unless: tuple[str, ...] = ()  # skip the pattern when any of these match (e.g. genuine warnings)
    compiled: tuple[re.Pattern, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        object.__setattr__(
            self,
            "compiled",
            tuple(re.compile("|".join(f"(?:{t})" for t in g), re.IGNORECASE) for g in self.groups),
        )
        object.__setattr__(self, "_unless", re.compile("|".join(self.unless), re.IGNORECASE) if self.unless else None)

    def matches(self, text: str) -> bool:
        if self._unless is not None and self._unless.search(text):
            return False
        return all(rx.search(text) for rx in self.compiled)


# Shared vocab
_CUT = (
    r"\bcut\b",
    r"disconnect",
    r"\bkat\b",
    r"कट",
    r"काट",
    r"खंडित",
    r"बंद",
    r"band ho",
    r"tonight",
    r"आज रात",
    r"आज रात्री",
)
_ELECTRIC = (
    r"electricity",
    r"\bbijli\b",
    r"\bbijlee\b",
    r"बिजली",
    r"वीज",
    r"light bill",
    r"\bmseb\b",
    r"msedcl",
    r"mahavitaran",
    r"महावितरण",
    r"power supply",
)
_URGENT = (
    r"urgent",
    r"immediately",
    r"within \d+ ?(hours|hrs|minutes|mins)",
    r"today",
    r"\btonight\b",
    r"last (date|day|chance|warning)",
    r"तुरंत",
    r"ताबडतोब",
    r"लगेच",
    r"आज ही",
    r"जल्दी",
)
_CALL_OR_CLICK = (
    r"\bcall\b",
    r"contact",
    r"click",
    r"\blink\b",
    r"https?://",
    r"www\.",
    r"संपर्क",
    r"कॉल",
    r"क्लिक",
    r"फोन कर",
)
_PAY = (
    r"\bpay\b",
    r"payment",
    r"transfer",
    r"send (money|rs|₹)",
    r"₹ ?\d",
    r"\brs\.? ?\d",
    r"\binr ?\d",
    r"fee",
    r"charges?",
    r"पैसे",
    r"भुगतान",
    r"रुपये",
    r"शुल्क",
)
_AUTHORITY = (
    r"\bcbi\b",
    r"\bed\b",
    r"enforcement directorate",
    r"narcotics",
    r"\bncb\b",
    r"customs",
    r"cyber ?(cell|crime) officer",
    r"\btrai\b",
    r"\brbi\b officer",
    r"police",
    r"पुलिस",
    r"पोलीस",
    r"income tax officer",
    r"mumbai crime branch",
)

PATTERNS: tuple[Pattern, ...] = (
    Pattern("electricity_disconnect", "electricity_bill", 70, (_ELECTRIC, _CUT, _CALL_OR_CLICK)),
    Pattern(
        "kyc_block",
        "kyc_update",
        55,
        (
            (r"\bkyc\b", r"pan ?card", r"aadhaa?r", r"केवायसी"),
            (r"update", r"expire", r"block", r"suspend", r"deactivat", r"बंद", r"ब्लॉक", r"अपडेट"),
        ),
    ),
    Pattern(
        "digital_arrest",
        "digital_arrest",
        75,
        (
            _AUTHORITY,
            (
                r"arrest",
                r"warrant",
                r"\bcase\b",
                r"\bfir\b",
                r"parcel",
                r"drugs",
                r"money laundering",
                r"video call",
                r"skype",
                r"गिरफ्तार",
                r"अटक",
                r"वारंट",
            ),
        ),
    ),
    Pattern(
        "otp_request",
        "otp_request",
        60,
        (
            (r"\botp\b", r"one ?time ?password", r"verification code", r"ओटीपी"),
            (r"share", r"tell", r"send", r"give", r"forward", r"बताएं", r"बताओ", r"सांगा", r"भेज", r"पाठवा"),
        ),
        unless=(
            r"(do not|don't|dont|never) (share|disclose|tell)",
            r"किसी (को|से) (भी )?(न|ना|मत) ",
            r"कोणालाही सांगू नका",
            r"शेयर न करें",
        ),
    ),
    Pattern(
        "upi_pin_to_receive",
        "upi_fraud",
        70,
        (
            (r"\bupi\b", r"\bpin\b", r"gpay", r"google pay", r"phonepe", r"paytm", r"qr ?code", r"scan"),
            (r"receive", r"refund", r"cashback", r"get money", r"credit(ed)? to your", r"पैसे मिल", r"प्राप्त", r"रिफंड"),
        ),
    ),
    Pattern(
        "lottery_prize",
        "lottery_prize",
        55,
        (
            (
                r"lottery",
                r"\bkbc\b",
                r"kaun banega",
                r"lucky draw",
                r"you (have )?won",
                r"winner",
                r"prize",
                r"इनाम",
                r"लॉटरी",
                r"बक्षीस",
                r"जीत",
            ),
            (
                r"claim",
                r"fee",
                r"tax",
                r"processing",
                r"registration",
                r"deposit",
                r"शुल्क",
                r"\bpay\b",
                r"contact",
                r"whatsapp",
            ),
        ),
    ),
    Pattern(
        "task_job",
        "job_task",
        55,
        (
            (
                r"part[- ]?time",
                r"work from home",
                r"daily (income|earning|payment)",
                r"earn ₹?\d",
                r"like (youtube )?videos",
                r"rate (hotels|products)",
                r"\btask\b",
                r"घर बैठे",
                r"कमाई",
                r"पार्ट टाइम",
            ),
            (r"telegram", r"whatsapp", r"₹ ?\d", r"\d+ ?(per|/) ?(day|task)", r"prepaid", r"join", r"salary"),
        ),
    ),
    Pattern(
        "investment_returns",
        "investment",
        55,
        (
            (
                r"guaranteed (returns?|profit)",
                r"double (your )?money",
                r"\d{2,3} ?% (returns?|profit)",
                r"stock tips?",
                r"ipo allot",
                r"crypto",
                r"trading (group|app)",
                r"पैसा डबल",
                r"गारंटी",
            ),
            (r"join", r"group", r"telegram", r"whatsapp", r"invest", r"app", r"link", r"https?://"),
        ),
    ),
    Pattern(
        "courier_customs",
        "courier",
        55,
        (
            (r"parcel", r"courier", r"fedex", r"dhl", r"india ?post", r"package", r"पार्सल"),
            (
                r"held",
                r"seized",
                r"customs",
                r"illegal",
                r"press \d",
                r"undelivered",
                r"address (is )?incomplete",
                r"redeliver",
                r"update address",
            ),
        ),
    ),
    Pattern(
        "relative_new_number",
        "relative_emergency",
        50,
        (
            (
                r"new number",
                r"lost (my )?phone",
                r"phone (is )?(broken|kharab)",
                r"नया नंबर",
                r"नवीन नंबर",
                r"हा माझा नवीन",
            ),
            (
                r"\bmom\b",
                r"\bmum\b",
                r"\bmaa\b",
                r"papa",
                r"\bdad\b",
                r"\baai\b",
                r"\bbaba\b",
                r"beta",
                r"urgent",
                r"money",
                r"पैसे",
                r"help",
            ),
        ),
    ),
    Pattern(
        "sextortion",
        "blackmail",
        70,
        (
            (r"video", r"photos?", r"recording", r"वीडियो", r"फोटो"),
            (r"viral", r"leak", r"upload", r"send to (your )?(family|contacts)", r"वायरल"),
            _PAY,
        ),
    ),
    Pattern(
        "instant_loan",
        "loan_app",
        40,
        (
            (
                r"instant loan",
                r"pre-?approved loan",
                r"loan (approved|sanctioned)",
                r"no documents?",
                r"without cibil",
                r"लोन",
            ),
            (r"download", r"apk", r"click", r"link", r"https?://", r"processing fee", r"app"),
        ),
    ),
    Pattern(
        "army_buyer_qr",
        "upi_fraud",
        55,
        (
            (r"\barmy\b", r"crpf", r"cisf", r"defence", r"फौजी", r"आर्मी"),
            (r"qr", r"scan", r"advance", r"olx", r"transfer", r"payment"),
        ),
    ),
    Pattern(
        "reward_points_expiry",
        "bank_rewards",
        50,
        (
            (r"reward points?", r"credit card points?", r"loyalty points?"),
            (r"expir", r"redeem", r"lapse"),
        ),
    ),
    Pattern(
        "tax_refund",
        "tax_refund",
        50,
        (
            (r"income tax", r"\bitr\b", r"tax refund", r"आयकर"),
            (r"refund", r"approved", r"verify", r"click", r"link", r"https?://"),
        ),
    ),
    Pattern(
        "fake_challan",
        "traffic_challan",
        45,
        (
            (r"e-?challan", r"traffic (fine|challan)", r"चालान"),
            (r"pay", r"link", r"https?://", r"click"),
        ),
    ),
    Pattern(
        "remote_access_app",
        "remote_access",
        65,
        (
            (r"anydesk", r"teamviewer", r"quick ?support", r"rustdesk", r"screen ?share"),
            (r"install", r"download", r"open", r"share", r"code"),
        ),
    ),
)

# Extra signals that add to any pattern above.
URGENCY = re.compile("|".join(_URGENT), re.IGNORECASE)
MONEY_ASK = re.compile("|".join(_PAY), re.IGNORECASE)
APK = re.compile(r"\.apk\b|download (the )?apk", re.IGNORECASE)
# Indian mobile numbers presented as a number to call (banks and boards use toll-free numbers instead)
MOBILE_NUMBER = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
