"""
Dynamic (DAST) XSS Context & Filter Probe Scanner.

Provides deterministic filter probe generation/parsing, HTTP security header
analysis, severity scoring, and asynchronous canary reflection scanning.
"""
from __future__ import annotations

import asyncio
import secrets
from typing import Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import aiohttp

from core.config import ReconConfig
from .context_parser import detect_contexts_in_html
from .models import ContextType, ProbeResult, Severity, XSSFinding
from .remediation import get_critical_chars_for_context, get_remediation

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


async def _fetch_text(
    session: aiohttp.ClientSession,
    url: str,
    method: str,
    form_data: Optional[Dict[str, str]],
    config: ReconConfig,
) -> Tuple[int, Dict[str, str], str]:
    """Perform an async HTTP request with retry and optional delay."""
    attempts = max(1, config.max_retries + 1)
    last_exc: Optional[Exception] = None
    for attempt in range(attempts):
        if config.request_delay > 0 and attempt > 0:
            await asyncio.sleep(config.request_delay)
        try:
            async with session.request(
                method,
                url,
                data=form_data if method == "POST" else None,
                allow_redirects=True,
            ) as resp:
                text = await resp.text(errors="replace")
                headers = {k: v for k, v in resp.headers.items()}
                return resp.status, headers, text
        except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
            last_exc = exc
            if attempt + 1 < attempts:
                await asyncio.sleep(0.15 * (attempt + 1))
    raise RuntimeError(f"HTTP request failed for {url}: {last_exc}")


async def scan_url_for_xss_context(
    url: str,
    config: Optional[ReconConfig] = None,
    params: Optional[Sequence[str]] = None,
    method: str = "GET",
    post_data: Optional[Dict[str, str]] = None,
    probe_filters: bool = True,
    language_hint: Optional[str] = None,
    session: Optional[aiohttp.ClientSession] = None,
) -> List[XSSFinding]:
    """
    Scan a target URL for reflected parameters, detect each reflection's exact XSS
    context, probe character encoding/filtering, and attach OWASP remediations.
    """
    cfg = config or ReconConfig()
    http_method = method.upper()
    parsed = urlsplit(url)
    existing_query_params = [k for k, _ in parse_qsl(parsed.query, keep_blank_values=True)]

    if http_method == "POST":
        base_form = dict(post_data or {})
        target_params = list(params) if params else list(base_form.keys())
    else:
        base_form = {}
        target_params = list(dict.fromkeys(list(existing_query_params) + list(params or [])))

    if not target_params:
        return []

    semaphore = asyncio.Semaphore(max(1, cfg.concurrency_limit))
    findings: List[XSSFinding] = []

    owns_session = session is None
    if owns_session:
        timeout = aiohttp.ClientTimeout(total=cfg.timeout)
        connector = aiohttp.TCPConnector(ssl=False if cfg.insecure else None)
        session = aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers={"User-Agent": cfg.user_agent},
        )

    assert session is not None

    async def _test_param(param_name: str) -> List[XSSFinding]:
        param_findings: List[XSSFinding] = []
        canary = f"wxss{secrets.token_hex(4)}"

        async with semaphore:
            if cfg.request_delay > 0:
                await asyncio.sleep(cfg.request_delay)

            if http_method == "POST":
                req_url = url
                req_form = dict(base_form)
                req_form[param_name] = canary
            else:
                req_url = _replace_query_param(url, param_name, canary)
                req_form = None

            try:
                _status, headers, body = await _fetch_text(session, req_url, http_method, req_form, cfg)
            except RuntimeError:
                return []

            matches = detect_contexts_in_html(body, canary)
            if not matches:
                return []

            is_html_renderable, header_notes = analyze_security_headers(headers)

            probe_body: Optional[str] = None
            probe_prefix = f"wxp{secrets.token_hex(3)}"
            probe_suffix = f"wxs{secrets.token_hex(3)}"
            if probe_filters:
                probe_payload = build_filter_probe(probe_prefix, probe_suffix)
                if http_method == "POST":
                    p_url = url
                    p_form = dict(base_form)
                    p_form[param_name] = probe_payload
                else:
                    p_url = _replace_query_param(url, param_name, probe_payload)
                    p_form = None
                try:
                    _, _, probe_body = await _fetch_text(session, p_url, http_method, p_form, cfg)
                except RuntimeError:
                    probe_body = None

            for match in matches:
                probe_res: Optional[ProbeResult] = None
                if probe_body is not None:
                    probe_res = parse_filter_probe_response(
                        probe_body,
                        probe_prefix,
                        probe_suffix,
                        match.context,
                        near_offset=match.offset,
                    )

                severity = _compute_dast_severity(match.context, probe_res, is_html_renderable)
                remediation = get_remediation(match.context, language=language_hint)

                param_findings.append(
                    XSSFinding(
                        mode="dast",
                        source=url,
                        parameter_or_sink=param_name,
                        context=match.context,
                        severity=severity,
                        line=match.line,
                        column=match.column,
                        snippet=match.snippet,
                        tag_name=match.tag_name,
                        attr_name=match.attr_name,
                        language=language_hint,
                        probe=probe_res,
                        headers_notes=list(header_notes),
                        remediation=remediation,
                    )
                )
        return param_findings

    try:
        tasks = [_test_param(p) for p in target_params]
        results = await asyncio.gather(*tasks)
        for batch in results:
            findings.extend(batch)
    finally:
        if owns_session:
            await session.close()

    return findings
