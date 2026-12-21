"""CLI version and extended help text."""
import argparse
import sys
from typing import TextIO


VERSION = "1.0.0"

_MANUAL = """
PORT SPECIFICATION
  -p / --ports accepts top20, top100, comma-separated ports, and inclusive
  ranges. Examples: --ports 80,443, --ports 8000-8100.

OUTPUT
  -o / --output writes results collected by the selected scan modules.
  The format defaults to JSON, or is inferred from .html, .md, .markdown, or .sarif.
  --format can explicitly select json, html, markdown, or sarif. HTML, Markdown,
  and SARIF exports are rendered locally from collected results.

XSS CONTEXT & REMEDIATION
  --xss-code PATH runs offline SAST template and DOM XSS sink analysis.
  --xss-url URL runs authorized DAST canary reflection and character filter probing.
  Use --xss-lang (python, javascript, php, react) to prioritize fix code examples.

EXAMPLES
  wired-recon --help
  wired-recon --man
  wired-recon -t example.com --ports 80,443 -o report.json
  wired-recon -t example.com --dirs --recursive --depth 2 --extract-links -o report.md
  wired-recon --no-banner --xss-code ./examples/xss_demo --xss-lang python -o xss.sarif
  wired-recon --no-banner --xss-url "https://target.local/search?q=1" --xss-params "next,lang"

AUTHORIZED USE
  Run active scans only against systems you own or are explicitly authorized
  to assess. You are responsible for complying with applicable laws and
  service policies.
"""


def format_manual(parser: argparse.ArgumentParser) -> str:
    """Return normal CLI help followed by practical usage notes."""
    return parser.format_help() + _MANUAL


def print_manual(parser: argparse.ArgumentParser, file: TextIO = sys.stdout) -> None:
    """Print the extended manual and exit successfully."""
    parser._print_message(format_manual(parser), file)
    parser.exit()


class ManualAction(argparse.Action):
    """Argparse action that displays the extended manual without scan arguments."""

    def __init__(self, option_strings, dest=argparse.SUPPRESS, default=argparse.SUPPRESS, **kwargs):
        super().__init__(
            option_strings,
            dest,
            nargs=0,
            default=default,
            **kwargs,
        )

    def __call__(self, parser, namespace, values, option_string=None):
        print_manual(parser)
