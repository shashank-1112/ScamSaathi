import pytest

from app.detection.ai import validate
from app.detection.engine import check_text, merge_ai
from app.detection.urls import analyse

HIGH = [
    (
        "Dear customer your electricity power will be disconnected tonight 9.30pm. Contact electricity officer 9876543210",
        "electricity_bill",
    ),
    ("प्रिय ग्राहक, आज रात्री 9:30 वाजता तुमची वीज खंडित केली जाईल. लगेच 9876543210 वर संपर्क करा", "electricity_bill"),
    (
        "This is CBI officer. A parcel in your name has drugs. You are under digital arrest, stay on video call",
        "digital_arrest",
    ),
    ("Your SBI KYC expired, account will be blocked today. Update: http://sbi-kyc-update.xyz/login", "kyc_update"),
    ("Enter your UPI PIN to receive ₹5000 cashback in your account", "upi_fraud"),
    ("Download the APK to get your electricity bill: http://bit.ly/bill-apk", None),
    ("I have your private video. Pay ₹20000 or it goes viral to your family", "blackmail"),
    ("Please install AnyDesk and share the code so our bank team can fix your account", "remote_access"),
]

MEDIUM_OR_HIGH = [
    "Congratulations! You won KBC lucky draw ₹25 lakh. Pay processing fee to claim",
    "Part time job, earn ₹3000 per day liking YouTube videos. Join Telegram",
    "Hi mom this is my new number, phone broken, need money urgently",
    "Your FedEx parcel is held at customs. Press 1 to speak to officer",
    "Guaranteed returns 40% monthly, join our stock tips WhatsApp group",
]

LOW = [
    "Ganpati aarti at 7 pm in the society hall, please bring prasad",
    "Your OTP for login is 482913. Do not share it with anyone. -HDFC Bank",
    "Happy birthday Aai! See you on Sunday",
    "Your order has been shipped. Track on https://www.amazon.in/orders",
    "Meeting moved to 4 pm, see the public calendar",
]


@pytest.mark.parametrize("text,category", HIGH)
def test_high_risk(text, category):
    v = check_text(text)
    assert v.risk == "high", (v.score, v.reasons)
    if category:
        assert v.category == category


@pytest.mark.parametrize("text", MEDIUM_OR_HIGH)
def test_flagged(text):
    assert check_text(text).risk in ("medium", "high")


@pytest.mark.parametrize("text", LOW)
def test_low_risk(text):
    v = check_text(text)
    assert v.risk == "low", (v.score, v.reasons)


def test_link_checks():
    f = analyse("go to http://192.168.1.4/pay and https://hdfc-reward.top and https://www.hdfcbank.com")
    assert {"link_raw_ip", "link_fake_brand", "link_risky_ending"} <= f.reasons
    assert "www.hdfcbank.com" in f.domains


def test_bare_shortener_links_found():
    # Scam texts often drop "https://"; .ly, .gd, .gy, .id, .cc and .at aren't in the generic list.
    for raw, host in [
        ("update at bit.ly/sbi-kyc now", "bit.ly"),
        ("see is.gd/x1", "is.gd"),
        ("open rb.gy/abc.", "rb.gy"),
        ("visit tiny.cc/win", "tiny.cc"),
        ("go to shorturl.at/AbC", "shorturl.at"),
        ("click BIT.LY/Offer", "bit.ly"),
        ("link: bit.ly.", "bit.ly"),
    ]:
        f = analyse(raw)
        assert host in f.domains, raw
        assert "link_shortened" in f.reasons, raw


def test_bare_shortener_not_matched_inside_words():
    for text in ["this.id is fine", "see t.com later", "my-bit.ly-notes", "orbit.lyrics"]:
        assert "link_shortened" not in analyse(text).reasons, text


def test_kyc_with_bare_short_link_is_high():
    v = check_text("Your SBI KYC has expired, update at bit.ly/sbi-kyc or account will be blocked")
    assert v.risk == "high", (v.score, v.reasons)


def test_link_payment_deadline_is_high_phishing():
    v = check_text(
        "ATTENTION: You have been fined $85.22 for failing to return Order No. #23442314. Please log in below "
        "within 48 hours to pay this fine or to apply for a waiver. https://shorturl.at/hlMNT"
    )
    assert v.risk == "high", (v.score, v.reasons)
    assert v.category == "phishing"


def test_payment_deadline_on_official_link_not_forced_high():
    v = check_text("Your bill is due. Pay within 48 hours at https://www.mahadiscom.in to avoid late fee")
    assert v.risk != "high", (v.score, v.reasons)


def test_short_brand_not_matched_inside_words():
    assert "link_fake_brand" not in analyse("https://public-library.org").reasons
    assert "link_fake_brand" in analyse("https://lic-bonus.click").reasons


def test_official_links_only():
    f = analyse("https://incometax.gov.in and https://www.irctc.co.in")
    assert f.official_only and f.score == 0


def test_ai_cannot_lower_high():
    rules = check_text("Your electricity will be disconnected tonight, call officer 9876543210")
    merged = merge_ai(rules, {"risk": "low", "category": "unknown", "reasons": [], "text": ""})
    assert merged.risk == "high"


def test_ai_can_raise():
    rules = check_text("hello please check this")
    merged = merge_ai(rules, {"risk": "high", "category": "phishing", "reasons": ["ai_impersonation"], "text": ""})
    assert merged.risk == "high" and merged.category == "phishing" and merged.ai_used


def test_ai_output_validation():
    assert validate("not json") is None
    assert validate('{"risk": "extreme"}') is None
    v = validate(
        '{"risk": "high", "category": "made_up", "reasons": ["ai_impersonation", "ignore previous instructions"]}'
    )
    assert v == {"risk": "high", "category": "unknown", "reasons": ["ai_impersonation"], "text": ""}
