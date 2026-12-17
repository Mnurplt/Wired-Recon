"""
Security hardening, ReDoS resilience, concurrency bound, and performance regression
tests for the Wired Recon XSS Context Engine (Phases 1-3).
"""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

import pytest

from core.config import ReconConfig
from modules.xss import (
    ContextType,
    analyze_html_snippet,
    detect_contexts_in_html,
    parse_filter_probe_response,
    scan_path_for_xss,
    scan_source_code,
    scan_url_for_xss_context,
)


# ---------------------------------------------------------------------------
# 1. ReDoS & Pathological Input Resilience
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "payload",
    [
        "{{ " + "a" * 50_000,
        "{{{ " + "a" * 50_000,
        "<%- " + "a" * 50_000,
        "<?php echo " + "a" * 50_000,
        "<!-- " + "-" * 50_000,
        "<script>const x = '" + "a" * 100_000,
        "$('" + "a" * 50_000 + "').html(",
        "<div " + "a=1 " * 20_000 + ">MARKER</div>",
    ],
)
def test_redos_resilience_on_pathological_inputs(payload: str):
    start = time.perf_counter()
    detect_contexts_in_html(payload, "MARKER")
    scan_source_code(payload, source_name="stress.html", language="python")
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0, f"Potential ReDoS / slowdown detected: {elapsed:.3f}s"


# ---------------------------------------------------------------------------
# 2. Security Edge Cases & Bypass Prevention
# ---------------------------------------------------------------------------

def test_dompurify_in_js_comments_does_not_bypass_dom_sink_detection():
    line_comment = "el.innerHTML = userInput; // TODO: wrap with DOMPurify.sanitize(userInput)"
    block_comment = "el.innerHTML = /* DOMPurify.sanitize(x) */ userInput;"
    real_call = "el.innerHTML = DOMPurify.sanitize(userInput);"

    assert len(scan_source_code(line_comment, "app.js", "javascript")) == 1
    assert len(scan_source_code(block_comment, "app.js", "javascript")) == 1
    assert len(scan_source_code(real_call, "app.js", "javascript")) == 0


def test_script_inside_html_comment_and_self_closing_script_do_not_corrupt_state():
    m1 = detect_contexts_in_html("<!-- <script> --><div>MARKER</div>", "MARKER")
    assert len(m1) == 1
    assert m1[0].context == ContextType.HTML_TEXT

    m2 = detect_contexts_in_html('<script src="app.js" /><div>MARKER</div>', "MARKER")
    assert len(m2) == 1
    assert m2[0].context == ContextType.HTML_TEXT


def test_binary_and_invalid_utf8_files_are_handled_safely(tmp_path: Path):
    bad_file = tmp_path / "corrupt.html"
    bad_file.write_bytes(b"\xff\xfe\x00<div>{{ bio | safe }}</div>\x80\x81")
    findings = scan_path_for_xss(tmp_path)
    assert len(findings) == 1
    assert findings[0].context == ContextType.HTML_TEXT


def test_hostile_snippet_serializes_cleanly_to_json():
    hostile = '<div>[bold red]<script>alert("XSS")</script>MARKER\x1b[31m</div>'
    findings = analyze_html_snippet(hostile, "MARKER")
    assert len(findings) == 1
    encoded = json.dumps(findings[0].to_dict(), ensure_ascii=False)
    decoded = json.loads(encoded)
    assert decoded["context"] == "HTML_TEXT"


def test_dast_filter_probe_parser_bounded_on_large_unmatched_body():
    huge_body = "wxpAAA" + ("x" * 200_000) + "wxsBBB"
    start = time.perf_counter()
    res = parse_filter_probe_response(huge_body, "wxpAAA", "wxsBBB", ContextType.HTML_TEXT)
    elapsed = time.perf_counter() - start
    # Suffix is outside the 512-byte bounded window -> returns None immediately
    assert res is None
    assert elapsed < 0.1


# ---------------------------------------------------------------------------
# 3. DAST Concurrency Semaphore Bound Enforcement
# ---------------------------------------------------------------------------

def test_dast_respects_concurrency_semaphore_limit():
    active = 0
    max_active = 0

    class _SlowResp:
        status = 200
        headers = {"Content-Type": "text/html"}

        async def text(self, errors: str = "replace") -> str:
            return "<html><body>clean</body></html>"

        async def __aenter__(self):
            nonlocal active, max_active
            active += 1
            max_active = max(max_active, active)
            await asyncio.sleep(0.01)
            return self

        async def __aexit__(self, *args):
            nonlocal active
            active -= 1
            return False

    class _SlowSession:
        def request(self, method: str, url: str, data=None, allow_redirects: bool = True):
            return _SlowResp()

    params = [f"p{i}" for i in range(25)]
    asyncio.run(
        scan_url_for_xss_context(
            url="https://example.test/search",
            params=params,
            config=ReconConfig(concurrency_limit=5, timeout=2.0),
            session=_SlowSession(),  # type: ignore[arg-type]
        )
    )
    assert 1 <= max_active <= 5


# ---------------------------------------------------------------------------
# 4. Performance & Scaling Regression Gates
# ---------------------------------------------------------------------------

def test_sast_large_template_scales_linearly():
    tpl_line = '<div class="row"><a href="{{ url }}">Link</a><span>{{ name }}</span></div>\n'
    tpl = tpl_line * 300  # 600 template expressions in ~22 KB
    start = time.perf_counter()
    findings = scan_source_code(tpl, source_name="large.html", language="python")
    elapsed = time.perf_counter() - start
    assert len(findings) == 300
    assert elapsed < 0.5, f"SAST template scan regressed to quadratic: {elapsed:.3f}s"


def test_context_parser_large_html_throughput():
    chunk = '<div class="card"><a href="/p">Item</a><input value="abc"><script>const v = "ok";</script></div>\n'
    doc = (chunk * 500) + '<script>const q = "MARKER";</script>\n' + (chunk * 500)
    start = time.perf_counter()
    matches = detect_contexts_in_html(doc, "MARKER")
    elapsed = time.perf_counter() - start
    assert len(matches) == 1
    assert matches[0].context == ContextType.JS_STRING_DOUBLE
    assert elapsed < 0.5, f"HTML parser slowdown on ~100 KB document: {elapsed:.3f}s"
