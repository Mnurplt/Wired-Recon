"""
Phase 1 unit & integration tests: Deterministic OWASP XSS Remediation Engine.
"""
from __future__ import annotations

import pytest

from modules.xss import (
    ContextType,
    detect_contexts_in_html,
    get_critical_chars_for_context,
    get_remediation,
)


def test_every_context_type_has_complete_remediation_advice():
    for ctx in ContextType:
        advice = get_remediation(ctx)
        assert advice.context == ctx
        assert advice.title
        assert advice.summary
        assert advice.why_vulnerable
        assert advice.encoding_rule
        assert advice.csp_recommendation
        assert advice.owasp_ref.startswith("https://cheatsheetseries.owasp.org/")


def test_every_context_type_has_critical_characters_defined():
    for ctx in ContextType:
        chars = get_critical_chars_for_context(ctx)
        assert isinstance(chars, list)
        assert len(chars) > 0


@pytest.mark.parametrize(
    "ctx,expected_char",
    [
        (ContextType.HTML_TEXT, "<"),
        (ContextType.HTML_ATTR_DOUBLE, '"'),
        (ContextType.HTML_ATTR_SINGLE, "'"),
        (ContextType.HTML_ATTR_UNQUOTED, " "),
        (ContextType.HTML_ATTR_URL, ":"),
        (ContextType.JS_STRING_SINGLE, "\\"),
        (ContextType.JS_STRING_DOUBLE, '"'),
        (ContextType.JS_TEMPLATE_LITERAL, "`"),
        (ContextType.JS_TEMPLATE_LITERAL, "$"),
    ],
)
def test_context_critical_chars_include_key_breakout_char(ctx: ContextType, expected_char: str):
    assert expected_char in get_critical_chars_for_context(ctx)


@pytest.mark.parametrize(
    "lang_hint,expected_first_lang",
    [
        ("php", "php"),
        ("react", "javascript"),
        ("jsx", "javascript"),
        ("ts", "javascript"),
        ("jinja2", "python"),
        ("django", "python"),
        ("python", "python"),
    ],
)
def test_language_prioritization_orders_matching_examples_first(
    lang_hint: str, expected_first_lang: str
):
    advice = get_remediation(ContextType.HTML_TEXT, language=lang_hint)
    assert advice.examples
    assert advice.examples[0].language == expected_first_lang


def test_returned_remediation_and_critical_chars_are_isolated_copies():
    advice_a = get_remediation(ContextType.HTML_TEXT)
    original_count = len(advice_a.examples)
    advice_a.examples.clear()

    advice_b = get_remediation(ContextType.HTML_TEXT)
    assert len(advice_b.examples) == original_count

    chars_a = get_critical_chars_for_context(ContextType.HTML_TEXT)
    chars_a.append("MUTATED")
    assert "MUTATED" not in get_critical_chars_for_context(ContextType.HTML_TEXT)


def test_remediation_to_dict_serializes_context_as_string():
    data = get_remediation(ContextType.HTML_ATTR_EVENT, language="python").to_dict()
    assert data["context"] == "HTML_ATTR_EVENT"
    assert isinstance(data["examples"], list)
    assert len(data["examples"]) >= 1
    assert "data-" in data["encoding_rule"]


def test_phase1_end_to_end_context_detection_to_remediation():
    html = (
        '<a href="USER_INPUT">Link</a>\n'
        '<button onclick="openUser(\'USER_INPUT\')">Open</button>\n'
        "<script>const q = 'USER_INPUT';</script>\n"
        "<input value=USER_INPUT>\n"
    )
    matches = detect_contexts_in_html(html, "USER_INPUT")
    assert len(matches) == 4

    advices = [get_remediation(m.context, language="python") for m in matches]
    assert [a.context for a in advices] == [
        ContextType.HTML_ATTR_URL,
        ContextType.HTML_ATTR_EVENT,
        ContextType.JS_STRING_SINGLE,
        ContextType.HTML_ATTR_UNQUOTED,
    ]
    assert "allowlist" in advices[0].encoding_rule.lower()
    assert "data-" in advices[1].encoding_rule.lower()
    assert "json" in advices[2].encoding_rule.lower()
    assert "quote" in advices[3].encoding_rule.lower()
