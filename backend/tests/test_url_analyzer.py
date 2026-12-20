import pytest

from app.services.url_analyzer import UrlValidationError, analyze_url


def ids(url):
    return {f["id"] for f in analyze_url(url)["findings"]}


def test_plain_https_known_site_is_low_and_https_not_trusted():
    r = analyze_url("https://www.google.com/search?q=cats")
    assert r["risk_score"] < 25
    assert any(f["id"] == "https_only_info" for f in r["findings"])


def test_ip_host_flagged():
    assert "ip_host" in ids("http://192.168.1.5/login.php")


def test_shortener_flagged_and_not_resolved():
    assert "shortener" in ids("https://bit.ly/3abcde")


def test_brand_in_subdomain_of_other_domain():
    assert "brand_misuse" in ids("https://paypal.com.evil-site.net/login")


def test_lookalike_digit_substitution():
    assert "lookalike" in ids("http://paypa1.com/verify")


def test_genuine_registered_domain_not_flagged_as_brand_misuse():
    assert "brand_misuse" not in ids("https://accounts.google.com/signin")


def test_many_subdomains_and_userinfo():
    assert "many_subdomains" in ids("http://a.b.c.d.example.com/")
    assert "userinfo" in ids("http://paypal.com@evil.example.net/")


def test_https_does_not_zero_the_score():
    assert analyze_url("https://secure-paypal-login.verify-account.xyz/update")["risk_score"] >= 50


@pytest.mark.parametrize("bad", ["", "   ", "javascript:alert(1)", "file:///etc/passwd", "data:text/html,hi", "http://", "ht tp://x.com",
                                 "http://nodot", "a" * 2100])
def test_invalid_urls_rejected(bad):
    with pytest.raises(UrlValidationError):
        analyze_url(bad)


def test_scheme_less_urls_are_accepted_with_http_assumption():
    assert "no_https" in ids("example.com/login")


def test_never_touches_network(monkeypatch):
    import socket
    def boom(*a, **k):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    monkeypatch.setattr(socket.socket, "connect", boom)
    analyze_url("http://paypa1-login.com/verify")


def test_reports_external_reputation_not_configured():
    r = analyze_url("https://example.com")
    assert r["checks"]["external_reputation"]["status"] == "not_configured"
    assert r["checks"]["local_heuristics"]["performed"] is True
