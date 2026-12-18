"""
Phase 4 tests: Rich presenter, SARIF v2.1.0 export, HTML/Markdown XSS reporting,
and recon.py CLI integration.
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from core.report import render_html_report, render_markdown_report
from modules.xss import (
    ContextType,
    Severity,
    XSSFinding,
    analyze_html_snippet,
    get_remediation,
    render_sarif_report,
    render_xss_findings_terminal,
)
import recon


def test_sarif_report_schema_and_rule_deduplication():
    findings = analyze_html_snippet(
        '<button onclick="a(\'USER\')">1</button><button onclick="b(\'USER\')">2</button>',
        "USER",
    )
    assert len(findings) == 2

    sarif = json.loads(render_sarif_report(findings, tool_version="1.0.0"))
    assert sarif["version"] == "2.1.0"
    run = sarif["runs"][0]
    assert run["tool"]["driver"]["name"] == "Wired Recon XSS Context Analyzer"
    # Two findings with the same context should produce ONE deduplicated rule
    assert len(run["tool"]["driver"]["rules"]) == 1
    assert run["tool"]["driver"]["rules"][0]["id"] == "XSS-HTML_ATTR_EVENT"
    assert len(run["results"]) == 2
    assert run["results"][0]["level"] == "error"


def test_terminal_presenter_handles_empty_safe_and_hostile_markup():
    # Empty list
    render_xss_findings_terminal([])

    # SAFE-only finding
    safe_finding = XSSFinding(
        mode="dast",
        source="https://example.test/search?q=1",
        parameter_or_sink="q",
        context=ContextType.HTML_TEXT,
        severity=Severity.SAFE,
        line=1,
        column=5,
        snippet="<div>&lt;safe&gt;</div>",
        remediation=get_remediation(ContextType.HTML_TEXT),
    )
    render_xss_findings_terminal([safe_finding])

    # Hostile Rich markup and HTML inside snippet must not raise MarkupError
    hostile = analyze_html_snippet('<div>[bold red]<script>alert(1)</script>USER</div>', "USER")
    render_xss_findings_terminal(hostile)


def test_html_and_markdown_reports_render_and_escape_xss_findings():
    findings = analyze_html_snippet('<button onclick="go(\'USER\')">x</button>', "USER")
    scan_results = {
        "target": "snippet",
        "xss_findings": [f.to_dict() for f in findings],
    }

    md = render_markdown_report(scan_results)
    html_out = render_html_report(scan_results)

    assert "## Xss Findings" in md
    assert "HTML_ATTR_EVENT" in md
    assert "<h2>Xss Findings</h2>" in html_out
    assert "HTML_ATTR_EVENT" in html_out
    # Raw <button tag must be escaped in the generated HTML report
    assert "<button onclick=" not in html_out
    assert "&lt;button onclick=" in html_out


def test_cli_parser_accepts_all_xss_flags_and_infers_sarif():
    parser = recon.build_cli_parser()
    args = parser.parse_args([
        "--xss-url", "https://example.test/search?q=1",
        "--xss-params", "lang,next",
        "--xss-method", "POST",
        "--xss-data", "a=1&b=2",
        "--xss-no-probe",
        "--xss-code", "templates/",
        "--xss-lang", "python",
        "--format", "sarif",
        "-o", "out.sarif",
    ])
    assert args.xss_url == "https://example.test/search?q=1"
    assert args.xss_params == "lang,next"
    assert args.xss_method == "POST"
    assert args.xss_data == "a=1&b=2"
    assert args.xss_no_probe is True
    assert args.xss_code == "templates/"
    assert args.xss_lang == "python"
    assert args.format == "sarif"
    assert recon._infer_report_format(Path("out.sarif"), None) == "sarif"


def test_cli_end_to_end_xss_code_mode_writes_sarif(tmp_path: Path, monkeypatch):
    tpl = tmp_path / "profile.html"
    tpl.write_text("<script>const u = '{{ username }}';</script>\n", encoding="utf-8")
    out_sarif = tmp_path / "xss.sarif"

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "recon.py",
            "--no-banner",
            "--xss-code",
            str(tpl),
            "--xss-lang",
            "python",
            "-o",
            str(out_sarif),
        ],
    )
    asyncio.run(recon.main_async())

    assert out_sarif.exists()
    sarif = json.loads(out_sarif.read_text(encoding="utf-8"))
    assert sarif["version"] == "2.1.0"
    results = sarif["runs"][0]["results"]
    assert len(results) == 1
    assert results[0]["ruleId"] == "XSS-JS_STRING_SINGLE"
