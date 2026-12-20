from __future__ import annotations

import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.case import Case

DISCLAIMER = ("This report is decision support, not a verdict or a substitute for expert investigation. The score is a "
              "heuristic risk indicator, not a calibrated probability. A low score does not prove a message or link is safe, "
              "and a high score does not prove fraud. URLs were analysed from their text only and were never visited.")


def _p(text: str, style) -> Paragraph:
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), style)


def build_pdf(case: Case) -> bytes:
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], textColor=colors.HexColor("#0b1f3a"), fontSize=18)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=colors.HexColor("#14548c"), fontSize=12, spaceBefore=10)
    body = ParagraphStyle("body", parent=ss["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("small", parent=body, fontSize=8, textColor=colors.HexColor("#444444"))

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=f"ScamShield AI case {case.id}")
    r = case.result
    story = [_p("ScamShield AI - Analysis Report", h1)]
    meta = [["Case ID", str(case.id)], ["Type", case.analysis_type], ["Source", case.source],
            ["Created (UTC)", case.created_at.strftime("%Y-%m-%d %H:%M:%S")],
            ["Risk category", case.risk_category], ["Heuristic risk score", f"{case.risk_score:.1f} / 100 (not a probability)"]]
    t = Table([[_p(a, body), _p(b, body)] for a, b in meta], colWidths=[45 * mm, 120 * mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b8c4d6")),
                           ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eaf1fa")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story += [t, _p("Summary", h2), _p(case.summary, body)]
    if case.input_excerpt:
        story += [_p("Analysed input (excerpt)", h2), _p(case.input_excerpt, body)]

    story.append(_p("Findings", h2))
    findings = [f for f in r.get("findings", []) if f.get("severity") != "info"]
    if not findings:
        story.append(_p("No warning indicators were triggered.", body))
    for f in findings:
        story.append(_p(f"[{f.get('severity', '').upper()}] {f['title']}", ParagraphStyle("fh", parent=body, fontName="Helvetica-Bold")))
        story.append(_p(f.get("explanation", ""), body))
        ev = f.get("evidence")
        if ev:
            story.append(_p("Evidence: " + (", ".join(ev) if isinstance(ev, list) else ev), small))
        story.append(Spacer(1, 3))

    if r.get("components"):
        story.append(_p("Score components", h2))
        for c in r["components"]:
            sc = "n/a" if c.get("score") is None else f"{c['score']}"
            story.append(_p(f"{c['label']}: score {sc}, weight {c['weight_in_final']}, status {c['status']}. {c.get('note') or ''}", body))
    if r.get("checks"):
        story.append(_p("Checks performed", h2))
        for k, v in r["checks"].items():
            story.append(_p(f"{k.replace('_', ' ').title()}: {v.get('note', '')}", body))

    story.append(_p("Recommended actions", h2))
    for rec in r.get("recommendations", []):
        story.append(_p("- " + rec, body))
    story += [_p("Limitations and disclaimer", h2), _p(DISCLAIMER, small)]
    doc.build(story)
    return buf.getvalue()
