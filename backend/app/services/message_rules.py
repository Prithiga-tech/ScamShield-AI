"""Transparent rule engine for scam-message indicators (English + Tamil-English/Tanglish)."""
from __future__ import annotations

import re
from dataclasses import dataclass

URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+|\b[a-z0-9\-]+(?:\.[a-z0-9\-]+)*\.(?:com|in|net|org|xyz|top|click|info|co|me|ly|io|link|site|online|app|tk|zip)(?:/[^\s<>\"']*)?")
NEGATION_RE = re.compile(r"(?i)\b(do not|don'?t|never|not)\s+(share|disclose|give|tell|reveal)\b|\bnever (asks?|ask)\b|share pannaadheenga|share panna vendaam|yaaridamum|\bwith the (driver|rider|delivery (partner|agent))\b|\bonly (when|after) you (board|receive)\b")

TAMIL_RANGE = re.compile(r"[\u0B80-\u0BFF]")


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    weight: float
    why: str
    patterns: tuple[str, ...]
    respects_negation: bool = False


RULES: tuple[Rule, ...] = (
    Rule("urgency", "Urgency or time pressure", 0.22,
         "Scammers rush you so you act before thinking or checking with someone.",
         (r"\burgent(ly)?\b", r"\bimmediately\b", r"\bright now\b", r"\bact now\b", r"\bwithin \d+\s*(hours?|hrs?|minutes?|mins?)\b",
          r"\blast (chance|warning|reminder)\b", r"\bexpires? (today|soon|tonight)\b", r"\bfinal notice\b", r"\bhurry\b",
          r"\budane\b", r"\bippove\b", r"\bseekiram\b", r"\binniki (kulla|ku)\b", r"உடனே", r"இப்போதே", r"விரைவில்")),
    Rule("threat", "Threat of blocking, penalty or legal action", 0.3,
         "Fear of losing access or being punished is a classic pressure tactic. Real organisations rarely threaten via SMS links.",
         (r"\b(account|card|sim|number|service|upi|wallet|electricity|power|connection|gas|water)\b[^.!?\n]{0,40}\b(will be|has been|is being|shall be|gets?)\b[^.!?\n]{0,15}\b(block(ed)?|suspend(ed)?|deactivat(ed|e)|clos(ed|e)|terminat(ed|e)|freez(e|ed)|restrict(ed)?|disconnect(ed)?)\b",
          r"\blegal action\b", r"\barrest(ed)?\b", r"\bwarrant\b", r"\bcourt\b[^.!?\n]{0,20}\bnotice\b", r"\bpenalty\b", r"\bfir (will|has)\b",
          r"\bblock\s*(aagidum|aayidum|panniduvom|pannuvom)\b", r"\bcancel\s*(aagidum|aayidum)\b", r"முடக்க", r"தடை செய்ய")),
    Rule("prize", "Prize, lottery or free-gift claim", 0.35,
         "Unexpected winnings are bait. You cannot win a contest you never entered.",
         (r"\byou('ve| have)? (won|been selected|been chosen)\b", r"\bcongratulations\b[^.!?\n]{0,60}\b(won|prize|winner|selected|reward)\b",
          r"\blotter(y|ies)\b", r"\blucky (draw|winner|customer)\b", r"\bclaim (your|the)? ?(prize|reward|gift|cashback|refund)\b",
          r"\bfree (iphone|gift|recharge|data|gold)\b", r"\bcash ?prize\b", r"\bjackpot\b",
          r"\bparisu\b", r"\bjeyichu(teenga|tinga)\b", r"\bunga number ku (parisu|lottery)\b", r"பரிசு", r"லாட்டரி")),
    Rule("credential_request", "Request for OTP, PIN, password or card details", 0.5,
         "Banks and genuine services never ask you to share OTPs, PINs, CVV or passwords. Anyone asking is trying to take over your account.",
         (r"\b(share|send|tell|give|provide|enter|submit|reply with|forward|confirm|read out)\b[^.!?\n]{0,40}\b(otp|one[- ]time (password|code)|pin|cvv|password|passcode|card number|net ?banking|aadhaa?r|pan (number|card))\b",
          r"\b(otp|pin|cvv|password)\b[^.!?\n]{0,25}\b(required|needed|to (verify|confirm|continue|proceed))\b",
          r"\botp[- ]?(ya|ai|a)?\s+(udane\s+|ippove\s+)?(anuppunga|sollunga|kudunga|share pannunga)\b", r"\bpin number (sollunga|anuppunga)\b", r"ஓடிபி[^.!?\n]{0,20}(சொல்|அனுப்ப|பகிர)"),
         respects_negation=True),
    Rule("payment_request", "Request for money, fee or unusual payment", 0.38,
         "Advance fees, 'processing charges' and gift-card or crypto payments are hard to reverse and typical of fraud.",
         (r"\b(pay|send|transfer|deposit|remit)\b[^.!?\n]{0,40}\b(rs\.?|inr|₹|\$|usd|fee|charges?|amount|money|deposit)\b",
          r"\b(processing|registration|clearance|customs|delivery|release|handling|advance) (fee|charges?)\b",
          r"\bgift ?cards?\b", r"\b(sent|transferred) (you )?(rs\.?|₹|\$)\s?[\d,]+[^.!?\n]{0,30}\bby mistake\b", r"\bsend (it )?back\b[^.!?\n]{0,30}\b(urgent|upi|now)", r"\b(bitcoin|btc|usdt|crypto)\b", r"\bwestern union\b", r"\bpay (via|using|through) (upi|gpay|phonepe|paytm)\b",
          r"\bpanam (anuppunga|kattunga|transfer)\b", r"\bfee kattunga\b", r"பணம் (அனுப்ப|செலுத்த)")),
    Rule("verification_pressure", "Account or KYC verification pressure", 0.35,
         "Messages demanding you 'verify', 'update KYC' or 'confirm details' through a link are a main phishing route.",
         (r"\b(verify|update|re-?activate|re-?validate|confirm|complete)\b[^.!?\n]{0,25}\b(your )?(account|kyc|pan|aadhaa?r|details|identity|profile|bank|card|wallet)\b",
          r"\bkyc\b[^.!?\n]{0,30}\b(expired?|pending|incomplete|update|suspended)\b", r"\bsuspicious (activity|login|transaction)\b",
          r"\bunusual (activity|sign-?in|login)\b", r"\blogin (to|and) (verify|confirm|secure)\b",
          r"\bkyc (update|pannunga|expire)\b", r"\baccount verify pannunga\b")),
    Rule("impersonation", "Claims to be a bank, authority or well-known brand", 0.18,
         "Scammers borrow trusted names. The name alone is not proof; check the sender and link independently.",
         (r"\bdear (customer|user|account holder|valued (customer|member)|sir/?madam)\b", r"\b(rbi|reserve bank|income tax|it department|customs|cbi|trai|telecom (dept|department)|police|cyber ?crime)\b",
          r"\b(sbi|hdfc|icici|axis bank|kotak|paytm|phonepe|gpay|google pay|amazon|flipkart|netflix|irctc|fedex|dhl|india post|epfo|uidai|aadhaa?r)\b",
          r"\bofficial (notice|message|representative)\b", r"\bcustomer (care|support) (executive|team)\b")),
    Rule("unsolicited_contact_action", "Asks you to call, install or move to another app", 0.3,
         "Moving you off the original channel, or asking you to install remote-access apps, is how scammers take control.",
         (r"\b(install|download)\b[^.!?\n]{0,25}\b(app|apk|anydesk|teamviewer|quicksupport|software)\b", r"\banydesk\b|\bteamviewer\b",
          r"\bcall (us |this number |now |back )?(immediately|urgently|now|on|at)?\s*[+\d]{6,}", r"\bwhats ?app (me|us)\b", r"\bcontact (us )?on telegram\b")),
    Rule("secrecy", "Asks you to keep it secret", 0.25,
         "Isolation ('do not tell anyone') stops you from getting a second opinion, which is why scammers insist on it.",
         (r"\bdo not (tell|inform|discuss with) (anyone|any one|your family|others)\b", r"\bkeep (this|it) (a )?(secret|confidential)\b", r"\bdon'?t tell (anyone|your)\b")),
    Rule("too_good_offer", "Unrealistic job, income or investment offer", 0.3,
         "Guaranteed high returns and easy work-from-home pay are standard recruitment and investment scams.",
         (r"\bguaranteed (returns?|profit|income)\b", r"\bdouble your (money|investment)\b", r"\bwork from home\b[^.!?\n]{0,50}\b(earn|per day|daily|salary)\b",
          r"\bearn (rs\.?|₹|\$)?\s?\d[\d,]*\s*(/|per )\s*(day|hour|week)\b", r"\bno experience (needed|required)\b[^.!?\n]{0,40}\b(earn|salary|income)\b",
          r"\bpart[- ]time job\b[^.!?\n]{0,40}\b(earn|income|salary)\b")),
)

_COMPILED = {r.id: [re.compile(p, re.I) for p in r.patterns] for r in RULES}


def extract_urls(text: str) -> list[str]:
    seen, out = set(), []
    for m in URL_RE.finditer(text):
        u = m.group(0).rstrip(".,);:!?")
        if u.lower() not in seen:
            seen.add(u.lower())
            out.append(u)
    return out


def _negated(text: str, start: int, end: int) -> bool:
    lo = max(0, start - 60)
    hi = min(len(text), end + 60)
    return bool(NEGATION_RE.search(text[lo:hi]))


def evaluate_rules(text: str) -> list[dict]:
    """Return triggered rules: id, title, weight, why, evidence (matched snippets)."""
    out = []
    for rule in RULES:
        snippets: list[str] = []
        for rx in _COMPILED[rule.id]:
            for m in rx.finditer(text):
                if rule.respects_negation and _negated(text, m.start(), m.end()):
                    continue
                snippet = text[max(0, m.start() - 15): m.end() + 15].strip().replace("\n", " ")
                if snippet and snippet not in snippets:
                    snippets.append(snippet)
                if len(snippets) >= 3:
                    break
            if len(snippets) >= 3:
                break
        if snippets:
            out.append({"id": rule.id, "title": rule.title, "weight": rule.weight, "why": rule.why, "evidence": snippets})
    return out


def has_tamil_or_tanglish(text: str) -> bool:
    if TAMIL_RANGE.search(text):
        return True
    return bool(re.search(r"(?i)\b(udane|ippove|seekiram|panni?dunga|pannunga|anuppunga|sollunga|kudunga|aagidum|parisu|panam|unga|ungal)\b", text))
