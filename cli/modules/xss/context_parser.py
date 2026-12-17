"""
Offset-tracking HTML / JavaScript / CSS state-machine context parser.

Determines the exact syntactic context of a marker (canary or template expression)
inside HTML, inline <script>, inline <style>, attributes, URLs, event handlers,
and comments without normalizing away character offsets or quote styles.
"""
from __future__ import annotations

from bisect import bisect_right
import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .models import ContextMatch, ContextType

URL_ATTRIBUTES = frozenset({
    "href",
    "src",
    "action",
    "formaction",
    "data",
    "poster",
    "cite",
    "background",
    "codebase",
    "xlink:href",
    "srcdoc",
})

RAW_SCRIPT_TAG = "script"
RAW_STYLE_TAG = "style"
RCDATA_TAGS = frozenset({"textarea", "title", "xmp", "noembed", "noframes"})


@dataclass
class _SpanContext:
    start: int
    end: int
    context: ContextType
    tag_name: Optional[str] = None
    attr_name: Optional[str] = None
    quote_char: Optional[str] = None


def _line_col(text: str, offset: int) -> Tuple[int, int]:
    """Return 1-based (line, column) for a 0-based character offset."""
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset - last_nl if last_nl != -1 else offset + 1
    return line, col


def _extract_snippet(text: str, offset: int, length: int, radius: int = 45) -> str:
    """Extract a single-line readable code snippet around an offset."""
    start = max(0, offset - radius)
    end = min(len(text), offset + length + radius)
    raw = text[start:end].replace("\r", "").replace("\n", " ")
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""
    return f"{prefix}{raw.strip()}{suffix}"


def analyze_js_context(js_code: str, target_offset: int) -> ContextType:
    """
    Determine the exact JavaScript lexical context at `target_offset` inside `js_code`.

    Handles single-quoted strings, double-quoted strings, ES6 template literals
    (including `${...}` expressions), line comments (`//`), block comments (`/* */`),
    and backslash escapes.
    """
    n = min(len(js_code), target_offset)
    i = 0
    state = "CODE"
    template_brace_stack: List[int] = []

    while i < n:
        ch = js_code[i]
        nxt = js_code[i + 1] if i + 1 < len(js_code) else ""

        if state == "CODE":
            if ch == "'":
                state = "SINGLE_QUOTE"
                i += 1
            elif ch == '"':
                state = "DOUBLE_QUOTE"
                i += 1
            elif ch == "`":
                state = "TEMPLATE"
                i += 1
            elif ch == "/" and nxt == "/":
                state = "LINE_COMMENT"
                i += 2
            elif ch == "/" and nxt == "*":
                state = "BLOCK_COMMENT"
                i += 2
            elif ch == "{" and template_brace_stack:
                template_brace_stack[-1] += 1
                i += 1
            elif ch == "}" and template_brace_stack:
                if template_brace_stack[-1] == 0:
                    template_brace_stack.pop()
                    state = "TEMPLATE"
                else:
                    template_brace_stack[-1] -= 1
                i += 1
            else:
                i += 1

        elif state == "SINGLE_QUOTE":
            if ch == "\\" and i + 1 < n:
                i += 2
            elif ch == "'":
                state = "CODE"
                i += 1
            else:
                i += 1

        elif state == "DOUBLE_QUOTE":
            if ch == "\\" and i + 1 < n:
                i += 2
            elif ch == '"':
                state = "CODE"
                i += 1
            else:
                i += 1

        elif state == "TEMPLATE":
            if ch == "\\" and i + 1 < n:
                i += 2
            elif ch == "`":
                state = "CODE"
                i += 1
            elif ch == "$" and nxt == "{":
                template_brace_stack.append(0)
                state = "CODE"
                i += 2
            else:
                i += 1

        elif state == "LINE_COMMENT":
            if ch in ("\n", "\r"):
                state = "CODE"
            i += 1

        elif state == "BLOCK_COMMENT":
            if ch == "*" and nxt == "/":
                state = "CODE"
                i += 2
            else:
                i += 1

    mapping = {
        "CODE": ContextType.JS_CODE,
        "SINGLE_QUOTE": ContextType.JS_STRING_SINGLE,
        "DOUBLE_QUOTE": ContextType.JS_STRING_DOUBLE,
        "TEMPLATE": ContextType.JS_TEMPLATE_LITERAL,
        "LINE_COMMENT": ContextType.JS_COMMENT,
        "BLOCK_COMMENT": ContextType.JS_COMMENT,
    }
    return mapping.get(state, ContextType.JS_CODE)


def _classify_attribute_context(attr_name: str, quote_char: Optional[str]) -> ContextType:
    """Map an HTML attribute name and its quote style to the most specific ContextType."""
    lowered = attr_name.lower()
    if lowered.startswith("on") and len(lowered) > 2:
        return ContextType.HTML_ATTR_EVENT
    if lowered in URL_ATTRIBUTES:
        return ContextType.HTML_ATTR_URL
    if lowered == "style":
        return ContextType.CSS_STYLE
    if quote_char == '"':
        return ContextType.HTML_ATTR_DOUBLE
    if quote_char == "'":
        return ContextType.HTML_ATTR_SINGLE
    return ContextType.HTML_ATTR_UNQUOTED


def _tokenize_html_spans(html: str) -> List[_SpanContext]:
    """
    Scan an HTML document into ordered non-overlapping syntactic spans with exact offsets.
    """
    spans: List[_SpanContext] = []
    n = len(html)
    i = 0

    while i < n:
        lt = html.find("<", i)
        if lt == -1:
            if i < n:
                spans.append(_SpanContext(i, n, ContextType.HTML_TEXT))
            break

        if lt > i:
            spans.append(_SpanContext(i, lt, ContextType.HTML_TEXT))

        if html.startswith("<!--", lt):
            end_comment = html.find("-->", lt + 4)
            end = end_comment + 3 if end_comment != -1 else n
            spans.append(_SpanContext(lt, end, ContextType.HTML_COMMENT))
            i = end
            continue

        if lt + 1 < n and html[lt + 1] in ("!", "?"):
            gt = html.find(">", lt + 2)
            end = gt + 1 if gt != -1 else n
            spans.append(_SpanContext(lt, end, ContextType.HTML_TEXT))
            i = end
            continue

        if lt + 1 < n and html[lt + 1] == "/":
            gt = html.find(">", lt + 2)
            end = gt + 1 if gt != -1 else n
            spans.append(_SpanContext(lt, end, ContextType.HTML_TAG_OR_ATTR_NAME))
            i = end
            continue

        if lt + 1 < n and (html[lt + 1].isalpha() or html[lt + 1] in ("_", "{", "%")):
            j = lt + 1
            while j < n and not html[j].isspace() and html[j] not in (">", "/"):
                j += 1
            tag_name = html[lt + 1 : j].lower()
            spans.append(_SpanContext(lt, j, ContextType.HTML_TAG_OR_ATTR_NAME, tag_name=tag_name))

            self_closing = False
            while j < n:
                while j < n and html[j].isspace():
                    j += 1
                if j >= n:
                    break
                if html[j] == ">":
                    j += 1
                    break
                if html[j] == "/" and j + 1 < n and html[j + 1] == ">":
                    self_closing = True
                    j += 2
                    break
                if html[j] == "/":
                    j += 1
                    continue

                attr_start = j
                while j < n and not html[j].isspace() and html[j] not in ("=", ">", "/"):
                    j += 1
                attr_name = html[attr_start:j]
                if j > attr_start:
                    spans.append(
                        _SpanContext(
                            attr_start,
                            j,
                            ContextType.HTML_TAG_OR_ATTR_NAME,
                            tag_name=tag_name,
                            attr_name=attr_name,
                        )
                    )

                while j < n and html[j].isspace():
                    j += 1

                if j < n and html[j] == "=":
                    j += 1
                    while j < n and html[j].isspace():
                        j += 1
                    if j >= n:
                        break

                    if html[j] in ('"', "'"):
                        quote = html[j]
                        val_start = j + 1
                        close_q = html.find(quote, val_start)
                        val_end = close_q if close_q != -1 else n
                        ctx = _classify_attribute_context(attr_name, quote)
                        spans.append(
                            _SpanContext(
                                val_start,
                                val_end,
                                ctx,
                                tag_name=tag_name,
                                attr_name=attr_name,
                                quote_char=quote,
                            )
                        )
                        j = close_q + 1 if close_q != -1 else n
                    else:
                        val_start = j
                        while j < n and not html[j].isspace() and html[j] != ">":
                            j += 1
                        ctx = _classify_attribute_context(attr_name, None)
                        spans.append(
                            _SpanContext(
                                val_start,
                                j,
                                ctx,
                                tag_name=tag_name,
                                attr_name=attr_name,
                                quote_char=None,
                            )
                        )

            i = j

            if not self_closing and tag_name == RAW_SCRIPT_TAG:
                close_match = re.search(r"</script\b[^>]*>", html[i:], re.IGNORECASE)
                block_end = i + close_match.start() if close_match else n
                spans.append(_SpanContext(i, block_end, ContextType.JS_CODE, tag_name=tag_name))
                i = block_end
            elif not self_closing and tag_name == RAW_STYLE_TAG:
                close_match = re.search(r"</style\b[^>]*>", html[i:], re.IGNORECASE)
                block_end = i + close_match.start() if close_match else n
                spans.append(_SpanContext(i, block_end, ContextType.CSS_STYLE, tag_name=tag_name))
                i = block_end
            elif not self_closing and tag_name in RCDATA_TAGS:
                close_match = re.search(rf"</{re.escape(tag_name)}\b[^>]*>", html[i:], re.IGNORECASE)
                block_end = i + close_match.start() if close_match else n
                spans.append(_SpanContext(i, block_end, ContextType.HTML_TEXT, tag_name=tag_name))
                i = block_end
            continue

        spans.append(_SpanContext(lt, lt + 1, ContextType.HTML_TEXT))
        i = lt + 1

    return spans


def _find_span_for_offset(
    spans: List[_SpanContext],
    span_starts: List[int],
    offset: int,
) -> Optional[_SpanContext]:
    """Locate the span containing `offset` in O(log S) time using binary search."""
    pos = bisect_right(span_starts, offset) - 1
    if pos >= 0:
        candidate = spans[pos]
        if candidate.start <= offset < candidate.end:
            return candidate
    return None


def detect_context_at_offset(
    html: str,
    offset: int,
    marker_length: int = 1,
    *,
    _spans: Optional[List[_SpanContext]] = None,
    _span_starts: Optional[List[int]] = None,
) -> ContextMatch:
    """Detect the exact XSS context at a specific 0-based `offset` in an HTML document."""
    spans = _spans if _spans is not None else _tokenize_html_spans(html)
    span_starts = _span_starts if _span_starts is not None else [s.start for s in spans]
    line, col = _line_col(html, offset)
    snippet = _extract_snippet(html, offset, marker_length)

    span = _find_span_for_offset(spans, span_starts, offset)
    if span is not None:
        ctx = span.context
        if ctx == ContextType.JS_CODE and span.tag_name == RAW_SCRIPT_TAG:
            js_block = html[span.start : span.end]
            ctx = analyze_js_context(js_block, offset - span.start)
        return ContextMatch(
            context=ctx,
            offset=offset,
            line=line,
            column=col,
            snippet=snippet,
            tag_name=span.tag_name,
            attr_name=span.attr_name,
            quote_char=span.quote_char,
        )

    return ContextMatch(
        context=ContextType.HTML_TEXT,
        offset=offset,
        line=line,
        column=col,
        snippet=snippet,
    )


def detect_contexts_in_html(html: str, marker: str) -> List[ContextMatch]:
    """Find every occurrence of `marker` in `html` and classify its exact XSS context."""
    if not marker:
        return []

    spans = _tokenize_html_spans(html)
    span_starts = [s.start for s in spans]
    matches: List[ContextMatch] = []
    start = 0

    while True:
        idx = html.find(marker, start)
        if idx == -1:
            break

        line, col = _line_col(html, idx)
        snippet = _extract_snippet(html, idx, len(marker))
        matched_span = _find_span_for_offset(spans, span_starts, idx)

        if matched_span is not None:
            ctx = matched_span.context
            if ctx == ContextType.JS_CODE and matched_span.tag_name == RAW_SCRIPT_TAG:
                js_block = html[matched_span.start : matched_span.end]
                ctx = analyze_js_context(js_block, idx - matched_span.start)
            matches.append(
                ContextMatch(
                    context=ctx,
                    offset=idx,
                    line=line,
                    column=col,
                    snippet=snippet,
                    tag_name=matched_span.tag_name,
                    attr_name=matched_span.attr_name,
                    quote_char=matched_span.quote_char,
                )
            )
        else:
            matches.append(
                ContextMatch(
                    context=ContextType.UNKNOWN,
                    offset=idx,
                    line=line,
                    column=col,
                    snippet=snippet,
                )
            )

        start = idx + len(marker)

    return matches
