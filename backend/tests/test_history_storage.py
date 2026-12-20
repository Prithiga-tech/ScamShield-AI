from app.database.session import SessionLocal, init_db
from app.services import case_service
from app.services.message_analyzer import analyze_message


def test_save_and_fetch_case_roundtrip():
    init_db()
    with SessionLocal() as db:
        text = "Your OTP is needed to complete the refund. Share it now."
        case = case_service.save_case(db, analyze_message(text), input_text=text)
        got = case_service.get_case(db, case.id)
        assert got.risk_category == case.risk_category
        assert got.result["findings"]
        assert len(got.input_excerpt) <= 160


def test_excerpt_can_be_disabled(monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), "store_input_excerpt", False)
    init_db()
    with SessionLocal() as db:
        c = case_service.save_case(db, analyze_message("hello"), input_text="secret text")
        assert c.input_excerpt == ""


def test_dashboard_stats_counts():
    with SessionLocal() as db:
        s = case_service.dashboard_stats(db)
        assert s["total_analyses"] >= 2
        assert len(s["activity"]) == 14
        assert sum(x["count"] for x in s["risk_distribution"]) == s["total_analyses"]
