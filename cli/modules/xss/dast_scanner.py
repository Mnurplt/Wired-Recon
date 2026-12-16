"""
Dynamic (DAST) XSS Context & Filter Probe Scanner.

Provides deterministic filter probe generation/parsing, HTTP security header
analysis, severity scoring, and asynchronous canary reflection scanning.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .models import ContextType, ProbeResult, Severity
from .remediation import get_critical_chars_for_context

# Ordered probe characters framed by collision-free markers Z0..Z12
PROBE_CHARS: Tuple[str, ...] = ("<", ">", '"', "'", "`", "/", "\\", "(", ")", ":", ";", " ")

_HTML_MIME_TYPES = (
    "text/html",
    "application/xhtml+xml",
    "application/xml",
    "text/xml",
    "image/svg+xml",
)


def build_filter_probe(prefix: str, suffix: str) -> str:
    """
    Build a compact, collision-free probe payload containing all PROBE_CHARS
    delimited by Z0, Z1, ..., Zn markers.
    """
    parts = [prefix]
    for idx, ch in enumerate(PROBE_CHARS):
        parts.append(f"Z{idx}{ch}")
    parts.append(f"Z{len(PROBE_CHARS)}{suffix}")
    return "".join(parts)


def parse_filter_probe_response(
    body: str,
    prefix: str,
    suffix: str,
    context: ContextType,
    near_offset: Optional[int] = None,
) -> Optional[ProbeResult]:
    """
    Inspect how each character in `PROBE_CHARS` was reflected (raw, encoded, or stripped).
    """
    occurrences: List[Tuple[int, str]] = []
    search_start = 0
    while True:
        start_idx = body.find(prefix, search_start)
        if start_idx == -1:
            break
        end_idx = body.find(suffix, start_idx + len(prefix), start_idx + len(prefix) + 512)
        if end_idx != -1:
            occurrences.append((start_idx, body[start_idx + len(prefix) : end_idx]))
        search_start = start_idx + len(prefix)

    if not occurrences:
        return None

    # Choose the occurrence closest to the original canary reflection offset if multiple exist
    if near_offset is not None and len(occurrences) > 1:
        occurrences.sort(key=lambda item: abs(item[0] - near_offset))
    segment = occurrences[0][1]

    raw_chars: List[str] = []
    encoded_chars: Dict[str, str] = {}
    stripped_chars: List[str] = []

    for idx, ch in enumerate(PROBE_CHARS):
        left_tag = f"Z{idx}"
        right_tag = f"Z{idx + 1}"
        left_pos = segment.find(left_tag)
        if left_pos == -1:
            continue
        right_pos = segment.find(right_tag, left_pos + len(left_tag))
        if right_pos == -1:
            continue
        observed = segment[left_pos + len(left_tag) : right_pos]
        if observed == ch:
            raw_chars.append(ch)
        elif observed == "":
            stripped_chars.append(ch)
        else:
            encoded_chars[ch] = observed

    critical = get_critical_chars_for_context(context)
    dangerous_unencoded = [ch for ch in critical if ch in raw_chars]

    return ProbeResult(
        raw_chars=raw_chars,
        encoded_chars=encoded_chars,
        stripped_chars=stripped_chars,
        dangerous_unencoded=dangerous_unencoded,
    )


def analyze_security_headers(headers: Dict[str, str]) -> Tuple[bool, List[str]]:
    """
    Inspect response headers relevant to XSS exploitability and defense-in-depth.

    Returns (is_html_renderable, notes).
    """
    lowered = {k.lower(): v for k, v in headers.items()}
    notes: List[str] = []

    content_type = lowered.get("content-type", "").lower()
    nosniff = "nosniff" in lowered.get("x-content-type-options", "").lower()

    is_html_renderable = True
    if content_type:
        if any(mime in content_type for mime in _HTML_MIME_TYPES):
            is_html_renderable = True
        elif nosniff:
            is_html_renderable = False
            notes.append(f"Non-HTML Content-Type ('{content_type}') with X-Content-Type-Options: nosniff.")
        else:
            notes.append(
                f"Non-HTML Content-Type ('{content_type}') without 'X-Content-Type-Options: nosniff' "
                "(MIME sniffing risk in legacy browsers)."
            )
    else:
        notes.append("Missing Content-Type header.")

    csp = lowered.get("content-security-policy", "")
    if not csp:
        notes.append("Missing Content-Security-Policy (CSP) header.")
    else:
        if "'unsafe-inline'" in csp:
            notes.append("CSP allows 'unsafe-inline', weakening inline XSS mitigation.")
        if "'unsafe-eval'" in csp:
            notes.append("CSP allows 'unsafe-eval', weakening DOM eval XSS mitigation.")

    return is_html_renderable, notes


def _compute_dast_severity(
    context: ContextType,
    probe: Optional[ProbeResult],
    is_html_renderable: bool,
) -> Severity:
    """Determine risk severity from context, filter probe results, and Content-Type."""
    if not is_html_renderable:
        return Severity.INFO

    if probe is not None:
        if not probe.dangerous_unencoded:
            return Severity.SAFE
        if context in (
            ContextType.JS_CODE,
            ContextType.HTML_ATTR_EVENT,
            ContextType.HTML_TAG_OR_ATTR_NAME,
        ):
            return Severity.CRITICAL
        if context in (
            ContextType.HTML_TEXT,
            ContextType.JS_STRING_DOUBLE,
            ContextType.JS_STRING_SINGLE,
            ContextType.JS_TEMPLATE_LITERAL,
            ContextType.HTML_ATTR_URL,
            ContextType.HTML_ATTR_UNQUOTED,
            ContextType.HTML_ATTR_DOUBLE,
            ContextType.HTML_ATTR_SINGLE,
        ):
            return Severity.HIGH
        return Severity.MEDIUM

    if context in (ContextType.JS_CODE, ContextType.HTML_ATTR_EVENT, ContextType.HTML_TAG_OR_ATTR_NAME):
        return Severity.HIGH
    return Severity.MEDIUM


def _replace_query_param(url: str, param: str, value: str) -> str:
    """Return a copy of `url` with query parameter `param` set to `value`."""
    parsed = urlsplit(url)
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    updated: List[Tuple[str, str]] = []
    replaced = False
    for k, v in pairs:
        if k == param and not replaced:
            updated.append((k, value))
            replaced = True
        else:
            updated.append((k, v))
    if not replaced:
        updated.append((param, value))
    new_query = urlencode(updated)
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))
