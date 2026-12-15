"""
Step 1 unit tests: Core HTML / JavaScript / CSS state-machine XSS context parser.
"""
from __future__ import annotations

import pytest

from modules.xss import (
    ContextType,
    analyze_js_context,
    detect_context_at_offset,
    detect_contexts_in_html,
)


@pytest.mark.parametrize(
    "doc,expected",
    [
        ("<div>Hello MARKER world</div>", ContextType.HTML_TEXT),
        ('<input type="text" value="MARKER">', ContextType.HTML_ATTR_DOUBLE),
        ("<input type='text' value='MARKER'>", ContextType.HTML_ATTR_SINGLE),
        ("<input type=text value=MARKER>", ContextType.HTML_ATTR_UNQUOTED),
        ('<a href="MARKER">link</a>', ContextType.HTML_ATTR_URL),
        ('<img src="https://x.test/MARKER.png">', ContextType.HTML_ATTR_URL),
        ('<button onclick="run(\'MARKER\')">Go</button>', ContextType.HTML_ATTR_EVENT),
        ("<!-- debug: MARKER -->", ContextType.HTML_COMMENT),
        ("<MARKER>body</MARKER>", ContextType.HTML_TAG_OR_ATTR_NAME),
        ('<div MARKER="1">x</div>', ContextType.HTML_TAG_OR_ATTR_NAME),
        ('<script>const x = "MARKER";</script>', ContextType.JS_STRING_DOUBLE),
        ("<script>const x = 'MARKER';</script>", ContextType.JS_STRING_SINGLE),
        ("<script>const x = `hello MARKER`;</script>", ContextType.JS_TEMPLATE_LITERAL),
        ("<script>const x = `hello ${MARKER}`;</script>", ContextType.JS_CODE),
        ("<script>const x = MARKER;</script>", ContextType.JS_CODE),
        ("<script>// note MARKER\nrun();</script>", ContextType.JS_COMMENT),
        ("<script>/* note MARKER */ run();</script>", ContextType.JS_COMMENT),
        ("<style>.box { color: MARKER; }</style>", ContextType.CSS_STYLE),
        ('<div style="color: MARKER">hi</div>', ContextType.CSS_STYLE),
        ("<textarea>MARKER</textarea>", ContextType.HTML_TEXT),
    ],
)
def test_single_context_detection(doc: str, expected: ContextType):
    matches = detect_contexts_in_html(doc, "MARKER")
    assert matches, f"Marker not found in {doc}"
    assert matches[0].context == expected


def test_multiple_reflections_in_different_contexts():
    doc = (
        "<html><head><title>MARKER</title></head>"
        '<body><input value="MARKER">'
        "<script>var q = 'MARKER';</script>"
        '<a href="MARKER">go</a></body></html>'
    )
    matches = detect_contexts_in_html(doc, "MARKER")
    contexts = [m.context for m in matches]
    assert contexts == [
        ContextType.HTML_TEXT,
        ContextType.HTML_ATTR_DOUBLE,
        ContextType.JS_STRING_SINGLE,
        ContextType.HTML_ATTR_URL,
    ]


def test_js_escaped_quotes_do_not_break_string_context():
    js = r'''const a = "escaped \" quote and MARKER";'''
    idx = js.index("MARKER")
    assert analyze_js_context(js, idx) == ContextType.JS_STRING_DOUBLE


def test_js_nested_template_literal_returns_to_template_after_expr():
    js = "const msg = `hi ${user.name}, welcome MARKER`;"
    idx = js.index("MARKER")
    assert analyze_js_context(js, idx) == ContextType.JS_TEMPLATE_LITERAL


def test_detect_context_at_exact_offset_tracks_line_and_column():
    doc = "<html>\n  <body>\n    <input value='MARKER'>\n  </body>\n</html>"
    idx = doc.index("MARKER")
    match = detect_context_at_offset(doc, idx, marker_length=len("MARKER"))
    assert match.context == ContextType.HTML_ATTR_SINGLE
    assert match.line == 3
    assert match.column == 19
    assert match.tag_name == "input"
    assert match.attr_name == "value"


def test_html_markup_inside_script_string_stays_js_context():
    doc = '<script>const tpl = "<div class=\'box\'>MARKER</div>";</script>'
    matches = detect_contexts_in_html(doc, "MARKER")
    assert len(matches) == 1
    assert matches[0].context == ContextType.JS_STRING_DOUBLE


def test_case_insensitive_tags_and_attributes():
    doc = (
        '<A HREF="MARKER">go</A>'
        '<IMG ONERROR="fn(\'MARKER\')">'
        "<SCRIPT>var a = 'MARKER';</SCRIPT>"
    )
    matches = detect_contexts_in_html(doc, "MARKER")
    assert [m.context for m in matches] == [
        ContextType.HTML_ATTR_URL,
        ContextType.HTML_ATTR_EVENT,
        ContextType.JS_STRING_SINGLE,
    ]


def test_boolean_attributes_and_unquoted_event_handler():
    doc = '<input disabled autofocus value=MARKER><img src=x onerror=alert(MARKER)>'
    matches = detect_contexts_in_html(doc, "MARKER")
    assert [m.context for m in matches] == [
        ContextType.HTML_ATTR_UNQUOTED,
        ContextType.HTML_ATTR_EVENT,
    ]


def test_malformed_unclosed_quote_and_missing_marker():
    unclosed = '<input value="MARKER'
    matches = detect_contexts_in_html(unclosed, "MARKER")
    assert len(matches) == 1
    assert matches[0].context == ContextType.HTML_ATTR_DOUBLE

    assert detect_contexts_in_html("<div>safe</div>", "MARKER") == []
    assert detect_contexts_in_html("<div>safe</div>", "") == []

