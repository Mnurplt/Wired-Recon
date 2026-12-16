"""
Phase 2 offline unit & mocked-async tests: Dynamic (DAST) XSS Context & Filter Probe Scanner.
"""
from __future__ import annotations

import asyncio
import html as html_lib
from typing import Dict, Optional, Tuple
from urllib.parse import parse_qs, urlsplit

from core.config import ReconConfig
from modules.xss import (
    ContextType,
    Severity,
    analyze_security_headers,
    build_filter_probe,
    parse_filter_probe_response,
    scan_url_for_xss_context,
)


class _FakeResponse:
    def __init__(self, status: int, headers: Dict[str, str], body: str):
        self.status = status
        self.headers = headers
        self._body = body

    async def text(self, errors: str = "replace") -> str:
        return self._body

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeSession:
    def __init__(self, handler):
        self._handler = handler
        self.requests: list[Tuple[str, str, Optional[Dict[str, str]]]] = []

    def request(self, method: str, url: str, data=None, allow_redirects: bool = True):
        self.requests.append((method, url, dict(data) if isinstance(data, dict) else None))
        status, headers, body = self._handler(method, url, data)
        return _FakeResponse(status, headers, body)


def test_filter_probe_distinguishes_raw_encoded_and_stripped_chars():
    prefix, suffix = "wxp111", "wxs222"
    payload = build_filter_probe(prefix, suffix)

    # 1. Properly HTML-escaped inside HTML_TEXT -> SAFE (no dangerous_unencoded)
    escaped_body = f"<div>{html_lib.escape(payload, quote=True)}</div>"
    res_safe = parse_filter_probe_response(escaped_body, prefix, suffix, ContextType.HTML_TEXT)
    assert res_safe is not None
    assert res_safe.dangerous_unencoded == []
    assert res_safe.encoded_chars["<"] == "&lt;"
    assert res_safe.encoded_chars[">"] == "&gt;"

    # 2. Only < and > escaped inside JS_STRING_SINGLE -> ' and \ remain raw!
    js_body = f"<script>var q = '{html_lib.escape(payload, quote=False)}';</script>"
    res_js = parse_filter_probe_response(js_body, prefix, suffix, ContextType.JS_STRING_SINGLE)
    assert res_js is not None
    assert "'" in res_js.dangerous_unencoded
    assert "\\" in res_js.dangerous_unencoded

    # 3. Stripped characters are reported separately
    stripped_body = f"<div>{payload.replace('<', '').replace('>', '')}</div>"
    res_stripped = parse_filter_probe_response(stripped_body, prefix, suffix, ContextType.HTML_TEXT)
    assert res_stripped is not None
    assert "<" in res_stripped.stripped_chars
    assert ">" in res_stripped.stripped_chars
    assert res_stripped.dangerous_unencoded == []


def test_security_headers_analysis_handles_json_nosniff_and_csp():
    renderable_json, notes_json = analyze_security_headers(
        {"Content-Type": "application/json", "X-Content-Type-Options": "nosniff"}
    )
    assert renderable_json is False
    assert any("nosniff" in n for n in notes_json)

    renderable_sniff, notes_sniff = analyze_security_headers(
        {"Content-Type": "application/json"}
    )
    assert renderable_sniff is True
    assert any("MIME sniffing" in n for n in notes_sniff)

    renderable_html, notes_html = analyze_security_headers(
        {
            "Content-Type": "text/html; charset=utf-8",
            "Content-Security-Policy": "script-src 'unsafe-inline' 'unsafe-eval'",
        }
    )
    assert renderable_html is True
    assert any("unsafe-inline" in n for n in notes_html)
    assert any("unsafe-eval" in n for n in notes_html)


def test_dast_get_scan_detects_vulnerable_and_safe_reflections():
    def handler(method: str, url: str, data) -> Tuple[int, Dict[str, str], str]:
        qs = parse_qs(urlsplit(url).query)
        q_val = qs.get("q", [""])[0]
        safe_val = qs.get("safe", [""])[0]
        body = (
            f"<html><body>"
            f"<p>{html_lib.escape(safe_val, quote=True)}</p>"
            f"<script>const search = '{q_val}';</script>"
            f"</body></html>"
        )
        return 200, {"Content-Type": "text/html; charset=utf-8"}, body

    session = _FakeSession(handler)
    findings = asyncio.run(
        scan_url_for_xss_context(
            url="https://example.test/search?q=1&safe=2",
            config=ReconConfig(concurrency_limit=5, timeout=2.0),
            language_hint="python",
            session=session,  # type: ignore[arg-type]
        )
    )
    by_param = {f.parameter_or_sink: f for f in findings}
    assert "q" in by_param
    assert by_param["q"].context == ContextType.JS_STRING_SINGLE
    assert by_param["q"].severity == Severity.HIGH
    assert by_param["q"].remediation is not None
    assert by_param["q"].remediation.examples[0].language == "python"
    assert by_param["q"].probe is not None
    assert "'" in by_param["q"].probe.dangerous_unencoded

    assert "safe" in by_param
    assert by_param["safe"].context == ContextType.HTML_TEXT
    assert by_param["safe"].severity == Severity.SAFE


def test_dast_post_scan_and_critical_event_context():
    def handler(method: str, url: str, data) -> Tuple[int, Dict[str, str], str]:
        assert method == "POST"
        comment = (data or {}).get("comment", "")
        body = f'<html><body><button onclick="preview(\'{comment}\')">Preview</button></body></html>'
        return 200, {"Content-Type": "text/html"}, body

    session = _FakeSession(handler)
    findings = asyncio.run(
        scan_url_for_xss_context(
            url="https://example.test/comment",
            method="POST",
            post_data={"comment": "hello"},
            config=ReconConfig(concurrency_limit=2, timeout=2.0),
            session=session,  # type: ignore[arg-type]
        )
    )
    assert len(findings) == 1
    assert findings[0].context == ContextType.HTML_ATTR_EVENT
    assert findings[0].severity == Severity.CRITICAL
    assert findings[0].probe is not None
    assert "'" in findings[0].probe.dangerous_unencoded


def test_dast_non_html_json_with_nosniff_downgrades_to_info():
    def handler(method: str, url: str, data) -> Tuple[int, Dict[str, str], str]:
        qs = parse_qs(urlsplit(url).query)
        q_val = qs.get("q", [""])[0]
        return (
            200,
            {"Content-Type": "application/json", "X-Content-Type-Options": "nosniff"},
            f'{{"query": "{q_val}"}}',
        )

    session = _FakeSession(handler)
    findings = asyncio.run(
        scan_url_for_xss_context(
            url="https://example.test/api/search?q=1",
            probe_filters=False,
            config=ReconConfig(concurrency_limit=2, timeout=2.0),
            session=session,  # type: ignore[arg-type]
        )
    )
    assert len(findings) == 1
    assert findings[0].severity == Severity.INFO
    assert findings[0].probe is None
    assert any("nosniff" in note for note in findings[0].headers_notes)
