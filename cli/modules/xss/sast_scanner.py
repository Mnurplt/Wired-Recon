"""
Static (SAST) XSS Context & DOM Sink Scanner.

Analyzes HTML templates (Jinja2, Django, PHP, EJS, Handlebars, Vue), JSX/TSX,
JavaScript/TypeScript, and Python files. Combines pattern matching with the
offset-tracking HTML/JS/CSS context parser so even auto-escaped template
expressions (e.g. `{{ var }}` inside `<script>`, `href=`, `onclick=`, or
unquoted attributes) are accurately flagged with context-specific remediations.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from .context_parser import (
    _tokenize_html_spans,
    detect_context_at_offset,
    detect_contexts_in_html,
)
from .models import ContextType, Severity, XSSFinding
from .remediation import get_remediation

SUPPORTED_EXTENSIONS = frozenset({
    ".html",
    ".htm",
    ".j2",
    ".jinja",
    ".jinja2",
    ".php",
    ".phtml",
    ".ejs",
    ".hbs",
    ".handlebars",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".vue",
    ".py",
})

SKIP_DIRS = frozenset({
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
})

# Contexts where default HTML autoescaping is NOT sufficient
AUTOESCAPE_INSUFFICIENT_CONTEXTS = frozenset({
    ContextType.HTML_ATTR_UNQUOTED,
    ContextType.HTML_ATTR_URL,
    ContextType.HTML_ATTR_EVENT,
    ContextType.HTML_TAG_OR_ATTR_NAME,
    ContextType.JS_STRING_DOUBLE,
    ContextType.JS_STRING_SINGLE,
    ContextType.JS_TEMPLATE_LITERAL,
    ContextType.JS_CODE,
    ContextType.JS_COMMENT,
    ContextType.CSS_STYLE,
})

# Template expression patterns
_JINJA_EXPR_RE = re.compile(r"\{\{\s*(.+?)\s*\}\}", re.DOTALL)
_HBS_RAW_RE = re.compile(r"\{\{\{\s*(.+?)\s*\}\}\}", re.DOTALL)
_EJS_RAW_RE = re.compile(r"<%-\s*(.+?)\s*%>", re.DOTALL)
_EJS_ESCAPED_RE = re.compile(r"<%=\s*(.+?)\s*%>", re.DOTALL)
_PHP_ECHO_RE = re.compile(r"<\?(?:=|php\s+echo\b)(.+?)\?>", re.IGNORECASE | re.DOTALL)
_PY_MARK_SAFE_RE = re.compile(r"\b(?:Markup|mark_safe)\s*\((.+?)\)")
_ALL_TEMPLATE_SPANS_RE = re.compile(
    r"\{\{\{.+?\}\}\}|\{\{.+?\}\}|<%[-=].+?%>|<\?(?:=|php\s+echo\b).+?\?>",
    re.IGNORECASE | re.DOTALL,
)
_DOMPURIFY_CALL_RE = re.compile(r"\bDOMPurify\.sanitize\s*\(")
_JS_COMMENT_STRIP_RE = re.compile(r"//[^\n]*|/\*.*?\*/")

# Common DOM taint sources used to elevate DOM sink confidence/severity
_DOM_TAINT_SOURCES_RE = re.compile(
    r"\b(?:location\.(?:search|hash|href|pathname)|document\.(?:URL|documentURI|referrer|cookie)|"
    r"window\.name|URLSearchParams)\b"
)

# DOM / Frontend sink patterns: (regex, ContextType, sink_label)
_DOM_SINK_PATTERNS: Sequence[Tuple[re.Pattern[str], ContextType, str]] = (
    (re.compile(r"\.innerHTML\s*(?:\+?=)"), ContextType.DOM_HTML_SINK, "innerHTML"),
    (re.compile(r"\.outerHTML\s*(?:\+?=)"), ContextType.DOM_HTML_SINK, "outerHTML"),
    (re.compile(r"\.insertAdjacentHTML\s*\("), ContextType.DOM_HTML_SINK, "insertAdjacentHTML"),
    (re.compile(r"\bdocument\.write(?:ln)?\s*\("), ContextType.DOM_HTML_SINK, "document.write"),
    (re.compile(r"\bdangerouslySetInnerHTML\s*=\s*\{\{"), ContextType.DOM_HTML_SINK, "dangerouslySetInnerHTML"),
    (re.compile(r"\bv-html\s*=\s*['\"]"), ContextType.DOM_HTML_SINK, "v-html"),
    (re.compile(r"\$\([^)]+\)\.html\s*\([^)]+\)"), ContextType.DOM_HTML_SINK, "jQuery.html()"),
    (re.compile(r"\beval\s*\("), ContextType.DOM_EXEC_SINK, "eval()"),
    (re.compile(r"\bnew\s+Function\s*\("), ContextType.DOM_EXEC_SINK, "new Function()"),
    (
        re.compile(r"\b(?:setTimeout|setInterval)\s*\(\s*['\"`]"),
        ContextType.DOM_EXEC_SINK,
        "setTimeout/setInterval(string)",
    ),
    (re.compile(r"\b(?:window\.)?location(?:\.href)?\s*="), ContextType.DOM_URL_SINK, "location.href"),
    (
        re.compile(r"\b(?:window\.)?location\.(?:assign|replace)\s*\("),
        ContextType.DOM_URL_SINK,
        "location.assign/replace",
    ),
)


def _infer_language(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".py", ".j2", ".jinja", ".jinja2"):
        return "python"
    if ext in (".php", ".phtml"):
        return "php"
    if ext in (".js", ".ts", ".jsx", ".tsx", ".vue", ".ejs", ".hbs", ".handlebars"):
        return "javascript"
    return "python"


def _line_col(text: str, offset: int) -> Tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset - last_nl if last_nl != -1 else offset + 1
    return line, col


def _line_snippet(text: str, offset: int) -> str:
    start = text.rfind("\n", 0, offset)
    end = text.find("\n", offset)
    line_start = 0 if start == -1 else start + 1
    line_end = len(text) if end == -1 else end
    return text[line_start:line_end].strip()[:180]


def _severity_for_sast_context(context: ContextType, is_raw: bool) -> Severity:
    if context in (
        ContextType.JS_CODE,
        ContextType.HTML_ATTR_EVENT,
        ContextType.HTML_TAG_OR_ATTR_NAME,
        ContextType.DOM_EXEC_SINK,
    ):
        return Severity.CRITICAL
    if is_raw or context in (
        ContextType.HTML_ATTR_URL,
        ContextType.HTML_ATTR_UNQUOTED,
        ContextType.JS_STRING_DOUBLE,
        ContextType.JS_STRING_SINGLE,
        ContextType.JS_TEMPLATE_LITERAL,
        ContextType.DOM_HTML_SINK,
        ContextType.DOM_URL_SINK,
    ):
        return Severity.HIGH
    return Severity.MEDIUM


def _mask_all_template_expressions(source: str) -> str:
    """
    Replace all template expressions with equal-length 'X' placeholders in one O(N)
    pass so HTML/JS tokenization runs once per file instead of once per expression.
    """
    return _ALL_TEMPLATE_SPANS_RE.sub(lambda m: "X" * (m.end() - m.start()), source)


def _strip_js_comments_on_line(line: str) -> str:
    """Remove // and /* */ comments from a single line before sanitizer checks."""
    return _JS_COMMENT_STRIP_RE.sub("", line)


def scan_source_code(
    source_code: str,
    source_name: str = "<snippet>",
    language: Optional[str] = None,
) -> List[XSSFinding]:
    """
    Statically analyze a single source/template string for context-aware XSS risks.
    """
    findings: List[XSSFinding] = []
    seen_keys: set[Tuple[int, str]] = set()
    lang = language or "python"

    def _add(
        offset: int,
        sink_label: str,
        context: ContextType,
        severity: Severity,
        detected_lang: str,
    ) -> None:
        line, col = _line_col(source_code, offset)
        key = (line, f"{sink_label}:{context.value}")
        if key in seen_keys:
            return
        seen_keys.add(key)
        findings.append(
            XSSFinding(
                mode="sast",
                source=source_name,
                parameter_or_sink=sink_label,
                context=context,
                severity=severity,
                line=line,
                column=col,
                snippet=_line_snippet(source_code, offset),
                language=detected_lang,
                remediation=get_remediation(context, language=detected_lang),
            )
        )

    ext = Path(source_name).suffix.lower() if source_name != "<snippet>" else ""
    is_jsx_or_js = ext in (".js", ".ts", ".jsx", ".tsx")
    is_jinja_eligible = ext in ("", ".html", ".htm", ".j2", ".jinja", ".jinja2") and not is_jsx_or_js

    # Lazily tokenize the masked document at most ONCE per file (O(N) + O(log S) lookups)
    masked_source: Optional[str] = None
    cached_spans = None
    cached_starts: Optional[List[int]] = None

    def _ctx_at(start: int, end: int) -> ContextType:
        nonlocal masked_source, cached_spans, cached_starts
        if masked_source is None:
            masked_source = _mask_all_template_expressions(source_code)
            cached_spans = _tokenize_html_spans(masked_source)
            cached_starts = [s.start for s in cached_spans]
        match = detect_context_at_offset(
            masked_source,
            start,
            marker_length=max(1, end - start),
            _spans=cached_spans,
            _span_starts=cached_starts,
        )
        return match.context

    # 1. Handlebars triple-stash raw output: {{{ var }}}
    if not is_jsx_or_js:
        for m in _HBS_RAW_RE.finditer(source_code):
            ctx = _ctx_at(m.start(), m.end())
            _add(
                m.start(),
                f"Handlebars raw {{{{{{{m.group(1).strip()}}}}}}}",
                ctx,
                _severity_for_sast_context(ctx, True),
                "javascript",
            )

    # 2. Jinja2 / Django expressions: {{ expr }}
    if is_jinja_eligible:
        for m in _JINJA_EXPR_RE.finditer(source_code):
            if m.start() > 0 and source_code[m.start() - 1] == "{":
                continue
            expr = m.group(1).strip()
            if re.match(r"^(?:url_for|static|csrf_token)\s*\(", expr):
                continue
            ctx = _ctx_at(m.start(), m.end())
            is_raw = bool(re.search(r"\|\s*safe\b", expr))
            has_tojson = bool(re.search(r"\|\s*tojson\b", expr))
            has_numeric_cast = bool(re.search(r"\|\s*(?:int|float)\b", expr))

            if is_raw:
                _add(
                    m.start(),
                    f"Template raw output: {{{{ {expr} }}}}",
                    ctx,
                    _severity_for_sast_context(ctx, True),
                    "python",
                )
            elif ctx in AUTOESCAPE_INSUFFICIENT_CONTEXTS:
                if ctx in (
                    ContextType.JS_CODE,
                    ContextType.JS_STRING_DOUBLE,
                    ContextType.JS_STRING_SINGLE,
                ) and (has_tojson or has_numeric_cast):
                    continue
                _add(
                    m.start(),
                    f"Context-unsafe template expr: {{{{ {expr} }}}}",
                    ctx,
                    _severity_for_sast_context(ctx, False),
                    "python",
                )

    # 3. EJS raw (<%- ... %>) and escaped (<%= ... %>) in dangerous contexts
    for m in _EJS_RAW_RE.finditer(source_code):
        ctx = _ctx_at(m.start(), m.end())
        _add(
            m.start(),
            f"EJS raw output: <%- {m.group(1).strip()} %>",
            ctx,
            _severity_for_sast_context(ctx, True),
            "javascript",
        )

    for m in _EJS_ESCAPED_RE.finditer(source_code):
        ctx = _ctx_at(m.start(), m.end())
        if ctx in AUTOESCAPE_INSUFFICIENT_CONTEXTS:
            _add(
                m.start(),
                f"EJS context-unsafe expr: <%= {m.group(1).strip()} %>",
                ctx,
                _severity_for_sast_context(ctx, False),
                "javascript",
            )

    # 4. PHP echo / short echo: <?= ... ?> or <?php echo ... ?>
    for m in _PHP_ECHO_RE.finditer(source_code):
        expr = m.group(1).strip()
        ctx = _ctx_at(m.start(), m.end())
        has_html_escape = bool(re.search(r"\b(?:htmlspecialchars|htmlentities)\s*\(", expr))
        has_json_encode = bool(re.search(r"\bjson_encode\s*\(", expr))
        has_intval = bool(re.search(r"\b(?:intval|\(int\))", expr))

        if has_intval:
            continue
        if has_json_encode and ctx in (
            ContextType.JS_CODE,
            ContextType.JS_STRING_DOUBLE,
            ContextType.JS_STRING_SINGLE,
        ):
            continue
        if not has_html_escape:
            _add(
                m.start(),
                f"PHP unescaped echo: {expr[:40]}",
                ctx,
                _severity_for_sast_context(ctx, True),
                "php",
            )
        elif ctx in AUTOESCAPE_INSUFFICIENT_CONTEXTS:
            _add(
                m.start(),
                f"PHP htmlspecialchars in unsafe context ({ctx.value})",
                ctx,
                _severity_for_sast_context(ctx, False),
                "php",
            )

    # 5. Python Markup(...) / mark_safe(...)
    if lang == "python" or source_name.endswith(".py"):
        for m in _PY_MARK_SAFE_RE.finditer(source_code):
            inner = m.group(1).strip()
            if re.match(r"^['\"][^'\"]*['\"]$", inner):
                continue
            _add(
                m.start(),
                f"Python raw HTML wrapper: {m.group(0)[:45]}",
                ContextType.HTML_TEXT,
                Severity.HIGH,
                "python",
            )

    # 6. DOM XSS Sinks (JS/TS/JSX/Vue/HTML inline scripts)
    file_has_taint_source = bool(_DOM_TAINT_SOURCES_RE.search(source_code))
    for pattern, sink_ctx, sink_label in _DOM_SINK_PATTERNS:
        for m in pattern.finditer(source_code):
            line_text = _line_snippet(source_code, m.start())
            code_only = _strip_js_comments_on_line(line_text)
            if _DOMPURIFY_CALL_RE.search(code_only):
                continue
            after_match = (
                code_only[code_only.find(m.group(0)) + len(m.group(0)) :].strip()
                if m.group(0) in code_only
                else ""
            )
            if sink_ctx == ContextType.DOM_HTML_SINK and re.match(r"^['\"][^'\"$]*['\"]\s*;?$", after_match):
                continue
            sev = _severity_for_sast_context(sink_ctx, is_raw=True)
            if file_has_taint_source and sev == Severity.HIGH:
                sev = Severity.CRITICAL
            _add(m.start(), f"DOM Sink: {sink_label}", sink_ctx, sev, "javascript")

    findings.sort(key=lambda f: (f.line, f.column))
    return findings


def scan_path_for_xss(target_path: Path) -> List[XSSFinding]:
    """
    Scan a single file or recursively scan a directory for XSS context vulnerabilities.
    """
    path = Path(target_path)
    if not path.exists():
        raise FileNotFoundError(f"Path not found: {path}")

    files: List[Path] = []
    if path.is_file():
        files.append(path)
    else:
        for candidate in sorted(path.rglob("*")):
            if not candidate.is_file():
                continue
            if any(part in SKIP_DIRS for part in candidate.parts):
                continue
            if candidate.suffix.lower() in SUPPORTED_EXTENSIONS:
                files.append(candidate)

    all_findings: List[XSSFinding] = []
    for file_path in files:
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lang = _infer_language(file_path)
        all_findings.extend(scan_source_code(content, source_name=str(file_path), language=lang))

    return all_findings


def analyze_html_snippet(
    html: str,
    marker: str,
    language: Optional[str] = None,
) -> List[XSSFinding]:
    """
    Directly analyze an HTML/JS snippet containing `marker` and return findings
    with exact context classification and deterministic OWASP remediations.
    """
    matches = detect_contexts_in_html(html, marker)
    findings: List[XSSFinding] = []
    for match in matches:
        sev = _severity_for_sast_context(match.context, is_raw=True)
        findings.append(
            XSSFinding(
                mode="snippet",
                source="<snippet>",
                parameter_or_sink=marker,
                context=match.context,
                severity=sev,
                line=match.line,
                column=match.column,
                snippet=match.snippet,
                tag_name=match.tag_name,
                attr_name=match.attr_name,
                language=language,
                remediation=get_remediation(match.context, language=language),
            )
        )
    return findings
