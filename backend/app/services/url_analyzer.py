"""Local, offline URL heuristics. This module NEVER makes network requests to the URL."""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import unquote, urlsplit

MAX_URL_LENGTH = 2048

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly",
    "rb.gy", "shorturl.at", "tiny.cc", "rebrand.ly", "s.id", "t.ly", "lnkd.in",
}
SUSPICIOUS_TLDS = {
    "zip", "mov", "top", "xyz", "tk", "ml", "ga", "cf", "gq", "click", "country", "kim",
    "work", "support", "loan", "icu", "cyou", "rest", "monster",
}
KEYWORDS = [
    "login", "signin", "sign-in", "verify", "verification", "secure", "security", "account",
    "update", "confirm", "banking", "wallet", "password", "otp", "kyc", "refund", "reward",
    "claim", "suspend", "unlock", "billing", "invoice", "payment",
]
BRANDS = [
    "paypal", "google", "apple", "microsoft", "amazon", "flipkart", "paytm", "phonepe",
    "sbi", "hdfc", "icici", "axis", "netflix", "facebook", "instagram", "whatsapp",
    "irctc", "incometax", "dhl", "fedex", "gpay", "airtel", "jio",
]
# Registered-domain approximation without the (network-fetched) public suffix list.
MULTI_PART_SUFFIXES = {
    "co.in", "gov.in", "nic.in", "ac.in", "org.in", "net.in", "co.uk", "org.uk", "ac.uk",
    "com.au", "co.nz", "co.za", "com.br", "co.jp", "com.sg", "com.my", "com.cn",
}
_LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "4": "a", "7": "t", "$": "s"})


class UrlValidationError(ValueError):
    pass


@dataclass
class UrlFinding:
    id: str
    title: str
    severity: str  # info | low | medium | high
    weight: float  # contribution 0..1 used by the noisy-OR score
    explanation: str
    evidence: str = ""


@dataclass
class ParsedUrl:
    original: str
    normalized: str
    scheme: str
    scheme_assumed: bool
    host: str
    port: int | None
    path: str
    query: str
    registered_domain: str
    subdomain_labels: list[str] = field(default_factory=list)


def normalize_url(raw: str) -> ParsedUrl:
    if raw is None:
        raise UrlValidationError("URL is required.")
    url = raw.strip()
    if not url:
        raise UrlValidationError("URL is empty.")
    if len(url) > MAX_URL_LENGTH:
        raise UrlValidationError(f"URL is longer than {MAX_URL_LENGTH} characters.")
    if re.search(r"[\s\x00-\x1f\x7f]", url):
        raise UrlValidationError("URL contains spaces or control characters.")

    scheme_assumed = False
    m = re.match(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):", url)
    if m and "://" not in url[:12] and not re.match(r"^[^/]+:\d+(/|$)", url):
        raise UrlValidationError(f"Only http and https links can be analysed (found '{m.group(1)}:').")
    if "://" not in url:
        url = "http://" + url
        scheme_assumed = True
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as exc:
        raise UrlValidationError("URL is malformed.") from exc
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https"):
        raise UrlValidationError(f"Only http and https links can be analysed (found '{scheme}').")
    host = (parts.hostname or "").lower().rstrip(".")
    if not host or ("." not in host and ":" not in host):
        raise UrlValidationError("URL has no valid host name.")
    if not re.fullmatch(r"[a-z0-9.\-_:\[\]%]+|[^\x00-\x7f]+.*", host):
        raise UrlValidationError("Host name contains invalid characters.")

    reg, subs = _split_host(host)
    return ParsedUrl(
        original=raw.strip(), normalized=url, scheme=scheme, scheme_assumed=scheme_assumed,
        host=host, port=port, path=parts.path or "", query=parts.query or "",
        registered_domain=reg, subdomain_labels=subs,
    )


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        pass
    # decimal (http://3232235777) or hex (0xC0A80001) encoded IPv4
    return bool(re.fullmatch(r"\d{8,10}", host) or re.fullmatch(r"0x[0-9a-f]{6,8}", host))


def _split_host(host: str) -> tuple[str, list[str]]:
    if _is_ip(host):
        return host, []
    labels = host.split(".")
    take = 2
    if len(labels) >= 3 and ".".join(labels[-2:]) in MULTI_PART_SUFFIXES:
        take = 3
    reg = ".".join(labels[-take:]) if len(labels) >= take else host
    subs = labels[:-take] if len(labels) > take else []
    return reg, subs


def _risk_category(score: float) -> str:
    if score < 25:
        return "Low indicators"
    if score < 50:
        return "Moderate"
    if score < 75:
        return "High"
    return "Critical"


def analyze_url(raw: str) -> dict:
    p = normalize_url(raw)
    findings: list[UrlFinding] = []
    host_labels = p.host.split(".")
    reg_label = p.registered_domain.split(".")[0]
    is_ip = _is_ip(p.host)
    path_lower = unquote(p.path + ("?" + p.query if p.query else "")).lower()

    # Transport
    if p.scheme == "http":
        note = " (no scheme was typed, so http was assumed)" if p.scheme_assumed else ""
        findings.append(UrlFinding("no_https", "Connection is not encrypted (HTTP)", "medium", 0.15,
            f"The link uses plain HTTP{note}. Data you type can be read in transit. "
            "Note: HTTPS alone would not prove a site is legitimate.", p.scheme))
    else:
        findings.append(UrlFinding("https_only_info", "HTTPS in use - not proof of safety", "info", 0.0,
            "Attackers also obtain free HTTPS certificates, so HTTPS says nothing about who runs the site."))

    # Host-level checks
    if is_ip:
        findings.append(UrlFinding("ip_host", "Host is a raw IP address", "high", 0.4,
            "Legitimate services almost always use a domain name. IP-address links hide who owns the site.", p.host))
    if "@" in p.original.split("//", 1)[-1].split("/", 1)[0]:
        findings.append(UrlFinding("userinfo", "Link contains '@' before the host", "high", 0.4,
            "Text before '@' is ignored by browsers, so the real destination is what comes after it. "
            "This trick makes a link look like a trusted site.", p.original))
    if p.host in SHORTENERS or p.registered_domain in SHORTENERS:
        findings.append(UrlFinding("shortener", "URL shortener hides the destination", "medium", 0.3,
            "Short links conceal where you will land. The final site cannot be seen without visiting it, "
            "which this tool deliberately does not do.", p.host))
    if "xn--" in p.host:
        findings.append(UrlFinding("punycode", "Internationalised (punycode) host name", "high", 0.35,
            "Punycode can render look-alike characters from other alphabets that imitate real brands.", p.host))
    elif any(ord(c) > 127 for c in p.host):
        findings.append(UrlFinding("unicode_host", "Host contains non-ASCII characters", "high", 0.35,
            "Non-ASCII characters can imitate familiar letters (homograph attack).", p.host))
    if not is_ip:
        n_sub = len(p.subdomain_labels)
        if n_sub >= 3:
            findings.append(UrlFinding("many_subdomains", f"Excessive subdomains ({n_sub})", "medium", 0.25,
                "Long subdomain chains are used to push the real domain out of view on small screens.", p.host))
        tld = host_labels[-1]
        if tld in SUSPICIOUS_TLDS:
            findings.append(UrlFinding("risky_tld", f"Top-level domain .{tld} is often abused", "low", 0.12,
                "This TLD is cheap or free and appears frequently in abuse reports. Many legitimate sites exist on it too.", f".{tld}"))
        if p.host.count("-") >= 3:
            findings.append(UrlFinding("many_hyphens", "Many hyphens in host name", "low", 0.12,
                "Hyphen-heavy names like 'secure-login-update-bank' are a common phishing pattern.", p.host))

        # Brand misuse
        norm_labels = [lbl.translate(_LEET) for lbl in host_labels]
        flagged = False
        for brand in BRANDS:
            in_host = any(brand in lbl for lbl in norm_labels)
            if not in_host:
                continue
            if reg_label.translate(_LEET) == brand and reg_label == brand:
                continue  # genuine registered domain label equals brand
            if reg_label != reg_label.translate(_LEET) and reg_label.translate(_LEET) == brand:
                findings.append(UrlFinding("lookalike", f"Look-alike spelling of '{brand}'", "high", 0.45,
                    "Digits or symbols replace letters (for example 1 for l) to imitate a known brand.", p.host))
            else:
                findings.append(UrlFinding("brand_misuse", f"Brand name '{brand}' used outside its own domain", "high", 0.4,
                    f"The name appears in the link, but the registered domain is '{p.registered_domain}'. "
                    "Check the part directly before the final '.com' or similar - that is who controls the site.",
                    p.host))
            flagged = True
            break
        if not flagged:
            for brand in BRANDS:
                if brand in path_lower and brand not in reg_label:
                    findings.append(UrlFinding("brand_in_path", f"Brand '{brand}' appears only in the path", "medium", 0.2,
                        "Putting a famous name after the domain is a cheap way to look official.", p.path[:80]))
                    break

    # Keywords
    kw_hits = sorted({k for k in KEYWORDS if k in p.host or k in path_lower})
    if kw_hits:
        w = min(0.1 + 0.05 * (len(kw_hits) - 1), 0.25)
        findings.append(UrlFinding("keywords", "Credential or urgency keywords in link", "medium" if len(kw_hits) > 1 else "low", w,
            "Words such as login, verify or secure are common in phishing links, but also in real ones. "
            "They raise risk only in combination with other signals.", ", ".join(kw_hits[:6])))

    # Structure
    if len(p.normalized) > 100:
        findings.append(UrlFinding("long_url", f"Very long URL ({len(p.normalized)} characters)", "low", 0.1,
            "Long links can bury suspicious parts or tracking and redirect parameters.", ""))
    if p.port and p.port not in (80, 443):
        findings.append(UrlFinding("odd_port", f"Non-standard port {p.port}", "medium", 0.2,
            "Public websites rarely use unusual ports.", str(p.port)))
    if "//" in p.path.lstrip("/") or re.search(r"(?:https?:|%3a%2f%2f)", p.query.lower()):
        findings.append(UrlFinding("embedded_redirect", "Another URL embedded in the link", "medium", 0.2,
            "A second address inside a link may be a redirect to a different site.", ""))
    if re.search(r"%[0-9a-f]{2}", p.path.lower()) and p.path.lower().count("%") >= 4:
        findings.append(UrlFinding("heavy_encoding", "Heavily percent-encoded path", "low", 0.1,
            "Encoding is sometimes used to disguise keywords.", ""))
    digits = sum(c.isdigit() for c in p.host)
    if not is_ip and digits >= 5:
        findings.append(UrlFinding("digit_heavy_host", "Many digits in host name", "low", 0.1,
            "Auto-generated throwaway domains tend to be digit-heavy.", p.host))
    if re.search(r"\.(exe|apk|scr|msi|bat|js|jar|zip|rar)(\?|$)", p.path.lower()):
        findings.append(UrlFinding("risky_download", "Link points to a downloadable file", "high", 0.3,
            "Installers and archives from unknown links are a common malware route.", p.path[-40:]))

    prod = 1.0
    for f in findings:
        prod *= 1 - f.weight
    score = round((1 - prod) * 100, 1)
    triggered = [f for f in findings if f.severity != "info"]
    if triggered:
        summary = f"{len(triggered)} warning sign(s) found in the link's structure."
    else:
        summary = "No structural warning signs found. This does not prove the link is safe."

    return {
        "analysis_type": "url",
        "input": p.original,
        "normalized_url": p.normalized,
        "host": p.host,
        "registered_domain": p.registered_domain,
        "risk_score": score,
        "risk_category": _risk_category(score),
        "score_type": "heuristic_risk_indicator",
        "calibrated_probability": None,
        "summary": summary,
        "findings": [f.__dict__ for f in findings],
        "recommendations": _url_recommendations(score),
        "checks": {
            "local_heuristics": {"performed": True, "note": "Offline checks of the link text only. The site was not visited."},
            "external_reputation": {"performed": False, "status": "not_configured",
                                    "note": "No external reputation service was consulted."},
        },
    }


def _url_recommendations(score: float) -> list[str]:
    recs = ["Do not open the link from a message you were not expecting.",
            "Go to the organisation's website by typing its address yourself or using its official app."]
    if score >= 50:
        recs.insert(0, "Do not click or enter any personal details on this link.")
        recs.append("Report the link to the impersonated organisation or to cybercrime.gov.in / 1930 (India).")
    recs.append("Treat this result as decision support; for important cases ask your IT or security team.")
    return recs
