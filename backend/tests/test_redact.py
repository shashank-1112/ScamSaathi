from app.redact import redact


def test_masks_personal_data():
    out = redact(
        "Call 9876543210, OTP is 482913, Aadhaar 1234 5678 9012, PAN ABCDE1234F, upi me@okhdfc, acct 123456789012345"
    )
    assert "9876543210" not in out and "98XXXXXX10" in out
    assert "482913" not in out
    assert "1234 5678 9012" not in out
    assert "ABCDE1234F" not in out
    assert "me@okhdfc" not in out
    assert "123456789012345" not in out


def test_truncates():
    assert len(redact("a " * 500)) <= 280
