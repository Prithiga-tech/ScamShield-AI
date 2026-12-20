from __future__ import annotations

from app.services import ml_service
from app.services.message_rules import evaluate_rules, extract_urls, has_tamil_or_tanglish
from app.services.url_analyzer import UrlValidationError, analyze_url

RULE_WEIGHT = 0.6
ML_WEIGHT = 0.4

RECOMMENDATIONS = {
    "urgency": "Pause. Real banks and agencies do not require action within minutes.",
    "threat": "Do not react to threats. Contact the organisation using the number on its official website or your card.",
    "prize": "Ignore the prize claim. You cannot win a contest you did not enter, and genuine prizes never require a fee.",
    "credential_request": "Never share OTPs, PINs, CVV or passwords. If you already did, call your bank's official helpline now and block the card or account.",
    "payment_request": "Do not send money. Payments made to scammers are rarely recoverable; report within the first hour if you already paid (India: call 1930).",
    "verification_pressure": "Do not verify details through a link in a message. Open the official app or type the website address yourself.",
    "impersonation": "A familiar name is not proof. Check the sender and call the organisation on an independently found number.",
    "unsolicited_contact_action": "Do not install apps or call numbers from unexpected messages, and never give remote access.",
    "too_good_offer": "Treat guaranteed returns and easy high-pay jobs as red flags. Research the company independently.",
    "suspicious_link": "Do not open the link. Review the URL findings below.",
}


def _category(score: float) -> str:
    if score < 25:
        return "Low indicators"
    if score < 50:
        return "Moderate"
    if score < 75:
        return "High"
    return "Critical"


def analyze_message(text: str) -> dict:
    hits = evaluate_rules(text)
    urls = extract_urls(text)

    link_results = []
    for u in urls[:3]:
        try:
            link_results.append(analyze_url(u))
        except UrlValidationError:
            continue

    findings = [
        {"id": h["id"], "title": h["title"], "severity": "high" if h["weight"] >= 0.35 else "medium" if h["weight"] >= 0.25 else "low",
         "weight": h["weight"], "explanation": h["why"], "evidence": h["evidence"]}
        for h in hits
    ]
    link_weight = 0.0
    if link_results:
        worst = max(link_results, key=lambda r: r["risk_score"])
        link_weight = round(min(0.08 + 0.6 * worst["risk_score"] / 100, 0.6), 3)
        flagged = [f["title"] for f in worst["findings"] if f["severity"] != "info"][:4]
        findings.append({
            "id": "suspicious_link", "title": "Message contains a link" + (" with warning signs" if worst["risk_score"] >= 25 else ""),
            "severity": "high" if worst["risk_score"] >= 50 else "medium" if worst["risk_score"] >= 25 else "low",
            "weight": link_weight,
            "explanation": "Links in unexpected messages are the main delivery route for phishing. Link text was inspected locally; it was not opened.",
            "evidence": [worst["host"]] + flagged,
        })

    prod = 1.0
    for f in findings:
        prod *= 1 - f["weight"]
    rule_score = round((1 - prod) * 100, 1)

    ml = ml_service.predict(text)
    if ml["available"]:
        ml_score = round(ml["probability"] * 100, 1)
        final = round(RULE_WEIGHT * rule_score + ML_WEIGHT * ml_score, 1)
        ml_component = {"name": "ml_model", "label": "TF-IDF + Logistic Regression", "status": "used", "score": ml_score,
                        "weight_in_final": ML_WEIGHT, "top_terms": ml["top_terms"],
                        "note": "Uncalibrated model output, not a true probability."}
        rule_w = RULE_WEIGHT
    else:
        final = rule_score
        ml_component = {"name": "ml_model", "label": "TF-IDF + Logistic Regression", "status": "unavailable",
                        "score": None, "weight_in_final": 0.0, "top_terms": [], "note": ml["error"]}
        rule_w = 1.0

    final = max(0.0, min(100.0, final))
    category = _category(final)
    n = len(findings)
    if n == 0:
        summary = "No scam indicators matched. This does not prove the message is genuine; verify unexpected requests independently."
    else:
        summary = f"{n} indicator(s) matched. Score is a heuristic risk indicator, not a verdict."

    recs = [RECOMMENDATIONS[f["id"]] for f in findings if f["id"] in RECOMMENDATIONS]
    recs += ["Do not reply, click links or call numbers in the message until you have verified the sender independently.",
             "If money or credentials were shared, contact your bank immediately and report at cybercrime.gov.in or 1930 (India)."]
    if final < 25 and n == 0:
        recs = ["If the message asks for money, codes or personal details, verify it through an official channel before acting."]
    seen, dedup = set(), []
    for r in recs:
        if r not in seen:
            seen.add(r)
            dedup.append(r)

    return {
        "analysis_type": "message",
        "risk_score": final,
        "risk_category": category,
        "score_type": "heuristic_risk_indicator",
        "calibrated_probability": None,
        "summary": summary,
        "language_hint": "Tamil / Tamil-English detected" if has_tamil_or_tanglish(text) else "English / other",
        "findings": findings,
        "components": [
            {"name": "rules", "label": "Transparent rule engine", "status": "used", "score": rule_score, "weight_in_final": rule_w,
             "note": "Noisy-OR combination of triggered indicator weights."},
            ml_component,
        ],
        "links": [{"url": r["input"], "risk_score": r["risk_score"], "risk_category": r["risk_category"]} for r in link_results],
        "recommendations": dedup,
        "char_count": len(text),
    }
