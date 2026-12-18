"""
Wired Recon XSS Context Detection & Deterministic Remediation Package.
"""
from .context_parser import analyze_js_context, detect_context_at_offset, detect_contexts_in_html
from .dast_scanner import (
    analyze_security_headers,
    build_filter_probe,
    parse_filter_probe_response,
    scan_url_for_xss_context,
)
from .models import (
    CodeExample,
    ContextMatch,
    ContextType,
    ProbeResult,
    RemediationAdvice,
    Severity,
    XSSFinding,
)
from .presenter import render_sarif_report, render_xss_findings_terminal
from .remediation import get_critical_chars_for_context, get_remediation
from .sast_scanner import analyze_html_snippet, scan_path_for_xss, scan_source_code

__all__ = [
    "CodeExample",
    "ContextMatch",
    "ContextType",
    "ProbeResult",
    "RemediationAdvice",
    "Severity",
    "XSSFinding",
    "analyze_html_snippet",
    "analyze_js_context",
    "analyze_security_headers",
    "build_filter_probe",
    "detect_context_at_offset",
    "detect_contexts_in_html",
    "get_critical_chars_for_context",
    "get_remediation",
    "parse_filter_probe_response",
    "render_sarif_report",
    "render_xss_findings_terminal",
    "scan_path_for_xss",
    "scan_source_code",
    "scan_url_for_xss_context",
]
