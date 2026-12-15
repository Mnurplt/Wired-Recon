"""
Wired Recon XSS Context Detection & Deterministic Remediation Package.
"""
from .context_parser import analyze_js_context, detect_context_at_offset, detect_contexts_in_html
from .models import (
    CodeExample,
    ContextMatch,
    ContextType,
    ProbeResult,
    RemediationAdvice,
    Severity,
    XSSFinding,
)

__all__ = [
    "CodeExample",
    "ContextMatch",
    "ContextType",
    "ProbeResult",
    "RemediationAdvice",
    "Severity",
    "XSSFinding",
    "analyze_js_context",
    "detect_context_at_offset",
    "detect_contexts_in_html",
]
