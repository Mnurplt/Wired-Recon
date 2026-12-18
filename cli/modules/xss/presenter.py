"""
Rich terminal presenter and SARIF v2.1.0 exporter for XSS context findings.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Sequence

from rich.markup import escape
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table

from core.logger import console, log_info, log_success, log_warn
from .models import Severity, XSSFinding

_SEVERITY_STYLES = {
    Severity.CRITICAL: "bold red",
    Severity.HIGH: "bold #e06c75",
    Severity.MEDIUM: "bold #d9bb6f",
    Severity.LOW: "bold #75c1c9",
    Severity.INFO: "dim #8ab6d3",
    Severity.SAFE: "bold #7bc994",
}

_SARIF_LEVELS = {
    Severity.CRITICAL: "error",
    Severity.HIGH: "error",
    Severity.MEDIUM: "warning",
    Severity.LOW: "note",
    Severity.INFO: "note",
    Severity.SAFE: "none",
}


def render_xss_findings_terminal(findings: Sequence[XSSFinding], show_examples: bool = True) -> None:
    """Render a summary table and context-specific remediation panels using Rich."""
    if not findings:
        log_success("No XSS context vulnerabilities detected.")
        return

    table = Table(
        title="[bold #75c1c9]XSS Context Analysis Findings[/bold #75c1c9]",
        show_lines=True,
    )
    table.add_column("#", style="dim", justify="right", width=3)
    table.add_column("Severity", justify="center")
    table.add_column("Mode", style="dim")
    table.add_column("Source : Line", style="#d6dbe2")
    table.add_column("Param / Sink", style="#8ab6d3")
    table.add_column("Context", style="bold #d9bb6f")

    for idx, finding in enumerate(findings, start=1):
        sev_style = _SEVERITY_STYLES.get(finding.severity, "white")
        loc = f"{finding.source}:{finding.line}"
        table.add_row(
            str(idx),
            f"[{sev_style}]{finding.severity.value}[/{sev_style}]",
            finding.mode.upper(),
            escape(loc),
            escape(finding.parameter_or_sink),
            escape(finding.context.value),
        )

    console.print(table)

    actionable = [f for f in findings if f.severity != Severity.SAFE]
    if not actionable:
        log_info("All reflected parameters appear properly encoded for their respective contexts.")
        return

    for idx, finding in enumerate(actionable, start=1):
        advice = finding.remediation
        lines: List[str] = [
            f"[bold]Location:[/bold] {escape(finding.source)} (line {finding.line}, col {finding.column})",
            f"[bold]Snippet:[/bold]  [dim]{escape(finding.snippet)}[/dim]",
        ]
        if finding.probe is not None:
            raw_str = ", ".join(repr(c) for c in finding.probe.dangerous_unencoded) or "none"
            enc_str = ", ".join(f"{k!r}->{v}" for k, v in finding.probe.encoded_chars.items()) or "none"
            lines.append(f"[bold]Unencoded Critical Chars:[/bold] {escape(raw_str)}")
            lines.append(f"[bold]Encoded Chars Observed:[/bold]   {escape(enc_str)}")
        if finding.headers_notes:
            lines.append("[bold]Header Notes:[/bold] " + escape(" | ".join(finding.headers_notes)))

        if advice is not None:
            lines.extend([
                "",
                f"[bold #7bc994]Fix Summary:[/bold #7bc994] {escape(advice.summary)}",
                f"[bold #d9bb6f]Why Vulnerable:[/bold #d9bb6f] {escape(advice.why_vulnerable)}",
                f"[bold #75c1c9]Encoding Rule:[/bold #75c1c9] {escape(advice.encoding_rule)}",
                f"[bold]Recommended CSP:[/bold] [dim]{escape(advice.csp_recommendation)}[/dim]",
                f"[bold]OWASP Ref:[/bold] [dim]{escape(advice.owasp_ref)}[/dim]",
            ])

        sev_style = _SEVERITY_STYLES.get(finding.severity, "white")
        title = (
            f"[{sev_style}]#{idx} [{finding.severity.value}] "
            f"{escape(finding.context.value)} — {escape(finding.parameter_or_sink)}[/{sev_style}]"
        )
        console.print(Panel("\n".join(lines), title=title, border_style="#4f6d82"))

        if show_examples and advice is not None and advice.examples:
            ex = advice.examples[0]
            lexer = "html" if ex.language in ("python", "php") and "<" in ex.vulnerable else ex.language
            console.print(f"  [bold #e06c75]Vulnerable ({escape(ex.framework)}):[/bold #e06c75]")
            console.print(Syntax(ex.vulnerable, lexer, theme="monokai", padding=(0, 2)))
            console.print(f"  [bold #7bc994]Secure ({escape(ex.framework)}):[/bold #7bc994]")
            console.print(Syntax(ex.secure, lexer, theme="monokai", padding=(0, 2)))
            if ex.notes:
                log_warn(f"Note: {ex.notes}")


def render_sarif_report(findings: Sequence[XSSFinding], tool_version: str = "1.0.0") -> str:
    """Export XSS context findings as a SARIF v2.1.0 JSON document for CI/CD integration."""
    rules_by_id: Dict[str, Dict[str, Any]] = {}
    results: List[Dict[str, Any]] = []

    for finding in findings:
        rule_id = f"XSS-{finding.context.value}"
        advice = finding.remediation
        if rule_id not in rules_by_id:
            rules_by_id[rule_id] = {
                "id": rule_id,
                "name": finding.context.value,
                "shortDescription": {
                    "text": advice.title if advice else finding.context.value,
                },
                "fullDescription": {
                    "text": advice.why_vulnerable if advice else "Context-sensitive XSS risk.",
                },
                "help": {
                    "text": (
                        f"{advice.summary}\n\nEncoding Rule: {advice.encoding_rule}\n"
                        f"CSP: {advice.csp_recommendation}"
                    )
                    if advice
                    else "Apply context-appropriate output encoding.",
                },
                "helpUri": advice.owasp_ref if advice else "",
                "properties": {"tags": ["security", "xss", finding.context.value.lower()]},
            }

        message_text = (
            f"{finding.parameter_or_sink} in {finding.context.value} context. "
            f"{advice.summary if advice else ''}"
        ).strip()

        results.append({
            "ruleId": rule_id,
            "level": _SARIF_LEVELS.get(finding.severity, "warning"),
            "message": {"text": message_text},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": finding.source},
                        "region": {
                            "startLine": max(1, finding.line),
                            "startColumn": max(1, finding.column),
                            "snippet": {"text": finding.snippet},
                        },
                    }
                }
            ],
            "properties": {
                "mode": finding.mode,
                "severity": finding.severity.value,
                "context": finding.context.value,
                "parameter_or_sink": finding.parameter_or_sink,
            },
        })

    sarif_doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "Wired Recon XSS Context Analyzer",
                        "version": tool_version,
                        "rules": list(rules_by_id.values()),
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(sarif_doc, indent=2, ensure_ascii=False)
