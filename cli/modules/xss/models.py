"""
Data models for the Wired Recon XSS Context Detection & Remediation Engine.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class ContextType(str, Enum):
    """Exact HTML / JS / CSS / DOM injection context taxonomy."""

    HTML_TEXT = "HTML_TEXT"
    HTML_ATTR_DOUBLE = "HTML_ATTR_DOUBLE"
    HTML_ATTR_SINGLE = "HTML_ATTR_SINGLE"
    HTML_ATTR_UNQUOTED = "HTML_ATTR_UNQUOTED"
    HTML_ATTR_URL = "HTML_ATTR_URL"
    HTML_ATTR_EVENT = "HTML_ATTR_EVENT"
    HTML_COMMENT = "HTML_COMMENT"
    HTML_TAG_OR_ATTR_NAME = "HTML_TAG_OR_ATTR_NAME"
    JS_STRING_DOUBLE = "JS_STRING_DOUBLE"
    JS_STRING_SINGLE = "JS_STRING_SINGLE"
    JS_TEMPLATE_LITERAL = "JS_TEMPLATE_LITERAL"
    JS_CODE = "JS_CODE"
    JS_COMMENT = "JS_COMMENT"
    CSS_STYLE = "CSS_STYLE"
    DOM_HTML_SINK = "DOM_HTML_SINK"
    DOM_EXEC_SINK = "DOM_EXEC_SINK"
    DOM_URL_SINK = "DOM_URL_SINK"
    UNKNOWN = "UNKNOWN"


class Severity(str, Enum):
    """Risk severity levels for XSS context findings."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"
    SAFE = "SAFE"


@dataclass
class CodeExample:
    """Language/framework-specific vulnerable vs. secure code comparison."""

    language: str
    framework: str
    vulnerable: str
    secure: str
    notes: str = ""


@dataclass
class RemediationAdvice:
    """Deterministic OWASP-aligned remediation guidance for a specific context."""

    context: ContextType
    title: str
    summary: str
    why_vulnerable: str
    encoding_rule: str
    csp_recommendation: str
    owasp_ref: str
    examples: List[CodeExample] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["context"] = self.context.value
        return data


@dataclass
class ContextMatch:
    """Raw context detection result from the HTML/JS/CSS state-machine parser."""

    context: ContextType
    offset: int
    line: int
    column: int
    snippet: str
    tag_name: Optional[str] = None
    attr_name: Optional[str] = None
    quote_char: Optional[str] = None


@dataclass
class ProbeResult:
    """Character encoding/filtering probe outcome for a reflected DAST parameter."""

    raw_chars: List[str] = field(default_factory=list)
    encoded_chars: Dict[str, str] = field(default_factory=dict)
    stripped_chars: List[str] = field(default_factory=list)
    dangerous_unencoded: List[str] = field(default_factory=list)


@dataclass
class XSSFinding:
    """Unified finding produced by DAST, SAST, or Snippet XSS analysis."""

    mode: str  # "dast", "sast", or "snippet"
    source: str  # Target URL, file path, or "snippet"
    parameter_or_sink: str
    context: ContextType
    severity: Severity
    line: int
    column: int
    snippet: str
    tag_name: Optional[str] = None
    attr_name: Optional[str] = None
    language: Optional[str] = None
    probe: Optional[ProbeResult] = None
    headers_notes: List[str] = field(default_factory=list)
    remediation: Optional[RemediationAdvice] = None

    def to_dict(self) -> Dict[str, Any]:
        """Serialize finding to a JSON-safe dictionary."""
        return {
            "mode": self.mode,
            "source": self.source,
            "parameter_or_sink": self.parameter_or_sink,
            "context": self.context.value,
            "severity": self.severity.value,
            "line": self.line,
            "column": self.column,
            "snippet": self.snippet,
            "tag_name": self.tag_name,
            "attr_name": self.attr_name,
            "language": self.language,
            "probe": asdict(self.probe) if self.probe is not None else None,
            "headers_notes": list(self.headers_notes),
            "remediation": self.remediation.to_dict() if self.remediation is not None else None,
        }
