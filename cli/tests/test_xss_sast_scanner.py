"""
Phase 3 offline unit tests: Static (SAST) Template, DOM Sink, Directory & Snippet XSS Scanner.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from modules.xss import (
    ContextType,
    Severity,
    analyze_html_snippet,
    scan_path_for_xss,
    scan_source_code,
)


def test_jinja_raw_and_context_unsafe_expressions():
    template = (
        "<div>{{ title }}</div>\n"
        "<div>{{ bio | safe }}</div>\n"
        '<a href="{{ next_url }}">Next</a>\n'
        "<script>const u = '{{ username }}';</script>\n"
        "<script>const safeU = {{ username | tojson }};</script>\n"
        "<script>const pageId = {{ page_id | int }};</script>\n"
        '<button onclick="openItem(\'{{ item_id }}\')">Open</button>\n'
        "<input value={{ query }}>\n"
        '<a href="{{ url_for(\'home\') }}">Home</a>\n'
    )
    findings = scan_source_code(template, source_name="profile.html", language="python")
    contexts = {f.context for f in findings}
    flagged_lines = {f.line for f in findings}

    # Safe autoescaped HTML text, | tojson, | int, and url_for() are NOT flagged
    assert 1 not in flagged_lines
    assert 5 not in flagged_lines
    assert 6 not in flagged_lines
    assert 9 not in flagged_lines

    assert ContextType.HTML_TEXT in contexts         # line 2: bio | safe
    assert ContextType.HTML_ATTR_URL in contexts     # line 3: href="{{ next_url }}"
    assert ContextType.JS_STRING_SINGLE in contexts  # line 4: '{{ username }}'
    assert ContextType.HTML_ATTR_EVENT in contexts   # line 7: onclick
    assert ContextType.HTML_ATTR_UNQUOTED in contexts  # line 8: value={{ query }}


def test_php_htmlspecialchars_in_unsafe_js_context_is_flagged():
    php_code = (
        "<div><?= htmlspecialchars($_GET['ok'], ENT_QUOTES, 'UTF-8') ?></div>\n"
        "<div><?= $_GET['raw'] ?></div>\n"
        "<script>const x = '<?= htmlspecialchars($_GET['js'], ENT_QUOTES) ?>';</script>\n"
        "<script>const y = <?= json_encode($_GET['safe_js'], JSON_HEX_TAG) ?>;</script>\n"
        "<script>const n = <?= intval($_GET['id']) ?>;</script>\n"
    )
    findings = scan_source_code(php_code, source_name="index.php", language="php")
    lines = {f.line for f in findings}
    assert 1 not in lines  # properly escaped HTML text
    assert 2 in lines      # unescaped echo
    assert 3 in lines      # htmlspecialchars inside JS string
    assert 4 not in lines  # json_encode in JS
    assert 5 not in lines  # intval in JS


def test_ejs_handlebars_and_python_markup_detection():
    ejs = "<div><%- rawHtml %></div>\n<a href=\"<%= nextUrl %>\">Go</a>\n<div><%= safeText %></div>\n"
    ejs_findings = scan_source_code(ejs, source_name="view.ejs", language="javascript")
    assert {f.line for f in ejs_findings} == {1, 2}

    hbs = "<div>{{{ rawBio }}}</div>\n"
    hbs_findings = scan_source_code(hbs, source_name="card.hbs", language="javascript")
    assert len(hbs_findings) == 1
    assert hbs_findings[0].context == ContextType.HTML_TEXT

    py_src = (
        'safe_static = Markup("<b>hi</b>")\n'
        "unsafe_dyn = Markup(user_html)\n"
        "unsafe_django = mark_safe(bio)\n"
    )
    py_findings = scan_source_code(py_src, source_name="views.py", language="python")
    assert {f.line for f in py_findings} == {2, 3}


def test_dom_sinks_dompurify_and_static_literal_suppression():
    js_code = (
        "const q = new URLSearchParams(location.search).get('q');\n"
        "document.getElementById('out').innerHTML = q;\n"
        "document.getElementById('clean').innerHTML = DOMPurify.sanitize(q);\n"
        'document.getElementById("empty").innerHTML = "";\n'
        "eval(q);\n"
        "window.location.href = q;\n"
    )
    findings = scan_source_code(js_code, source_name="app.js", language="javascript")
    contexts = {f.context for f in findings}
    lines = {f.line for f in findings}
    assert 2 in lines
    assert 3 not in lines  # suppressed by DOMPurify.sanitize
    assert 4 not in lines  # suppressed static literal assignment
    assert 5 in lines
    assert 6 in lines
    assert contexts == {
        ContextType.DOM_HTML_SINK,
        ContextType.DOM_EXEC_SINK,
        ContextType.DOM_URL_SINK,
    }
    # Presence of location.search taint source elevates severity to CRITICAL
    assert all(f.severity == Severity.CRITICAL for f in findings)


def test_jsx_does_not_trigger_jinja_false_positive_and_skips_ignored_dirs(tmp_path: Path):
    (tmp_path / "page.ejs").write_text("<div><%- userHtml %></div>", encoding="utf-8")
    (tmp_path / "comp.jsx").write_text(
        "export const C = ({x}) => <div dangerouslySetInnerHTML={{ __html: x }} />;",
        encoding="utf-8",
    )
    (tmp_path / "app.vue").write_text(
        '<template><div v-html="bio"></div></template>',
        encoding="utf-8",
    )
    ignored = tmp_path / "node_modules" / "pkg"
    ignored.mkdir(parents=True)
    (ignored / "bad.js").write_text("el.innerHTML = userInput;", encoding="utf-8")

    findings = scan_path_for_xss(tmp_path)
    assert len(findings) == 3
    assert all("node_modules" not in f.source for f in findings)

    with pytest.raises(FileNotFoundError):
        scan_path_for_xss(tmp_path / "does_not_exist.html")


def test_analyze_html_snippet_returns_context_and_remediation():
    findings = analyze_html_snippet(
        '<a href="USER_INPUT">click</a>',
        "USER_INPUT",
        language="python",
    )
    assert len(findings) == 1
    assert findings[0].mode == "snippet"
    assert findings[0].context == ContextType.HTML_ATTR_URL
    assert findings[0].remediation is not None
    assert findings[0].remediation.examples[0].language == "python"
