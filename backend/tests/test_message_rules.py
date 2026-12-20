import pytest

from app.services.message_analyzer import analyze_message
from app.services.message_rules import evaluate_rules, extract_urls

SUSPICIOUS = [
    ("URGENT: Your SBI account will be blocked today. Update your KYC now at http://sbi-kyc-update.top/login", {"urgency", "threat"}),
    ("Congratulations! You have won Rs 25,00,000 in the lucky draw. Claim your prize by paying a processing fee.", {"prize", "payment_request"}),
    ("Please share your OTP with me to confirm the refund.", {"credential_request"}),
    ("Ungal OTP-ya udane anuppunga, illana ungal bank account close aagidum.", {"credential_request"}),
    ("Hi, I accidentally sent you Rs 20,000 by mistake. Please send it back urgently to this UPI id.", {"payment_request"}),
]
LEGITIMATE = [
    "Your OTP for login is 482913. It is valid for 10 minutes. Do not share this OTP with anyone, including bank staff.",
    "Hi, your Swiggy order #48213 is out for delivery and will arrive in about 15 minutes.",
    "Your Uber ride with Arun has arrived. Share OTP 5521 with the driver only when you board.",
    "Hey, are we still meeting for lunch at 1? I'll be near the metro station.",
    "Ungal OTP 392011. Idhai yaaridamum share pannaadheenga.",
    "Credit alert: Rs 30,000 salary credited to your account ending 4421 on 01 Oct.",
]


@pytest.mark.parametrize("text,expected", SUSPICIOUS)
def test_suspicious_messages_trigger_expected_rules(text, expected):
    ids = {h["id"] for h in evaluate_rules(text)}
    assert expected <= ids


@pytest.mark.parametrize("text,expected", SUSPICIOUS)
def test_suspicious_messages_score_at_least_moderate(text, expected):
    assert analyze_message(text)["risk_score"] >= 25


@pytest.mark.parametrize("text", LEGITIMATE)
def test_legitimate_messages_are_not_flagged_high(text):
    r = analyze_message(text)
    assert r["risk_score"] < 50, r
    assert not any(f["id"] == "credential_request" for f in r["findings"])


def test_otp_warning_text_is_not_a_credential_request():
    assert not evaluate_rules("Never share your OTP with anyone.")


def test_result_never_claims_safety_or_probability():
    r = analyze_message("Lunch at 1?")
    assert r["score_type"] == "heuristic_risk_indicator"
    assert r["calibrated_probability"] is None
    assert "safe" not in r["summary"].lower().replace("not prove", "")


def test_components_explain_score_contributions():
    r = analyze_message("URGENT: verify your account now http://x-bank-login.top")
    names = {c["name"] for c in r["components"]}
    assert names == {"rules", "ml_model"}
    assert all("weight_in_final" in c for c in r["components"])


def test_extract_urls():
    assert extract_urls("see https://a.com/x, and bit.ly/abc.") == ["https://a.com/x", "bit.ly/abc"]


def test_tamil_script_detected():
    assert "Tamil" in analyze_message("உடனே KYC புதுப்பிக்க இந்த இணைப்பை கிளிக் செய்யவும்")["language_hint"]


def test_missing_model_falls_back_to_rules_only(monkeypatch):
    from app.services import ml_service
    monkeypatch.setattr(ml_service, "predict", lambda t: {"available": False, "probability": None, "top_terms": [], "error": "missing"})
    r = analyze_message("Please share your OTP with me to confirm the refund.")
    ml = next(c for c in r["components"] if c["name"] == "ml_model")
    assert ml["status"] == "unavailable" and ml["score"] is None
    assert r["risk_score"] == next(c for c in r["components"] if c["name"] == "rules")["score"]
