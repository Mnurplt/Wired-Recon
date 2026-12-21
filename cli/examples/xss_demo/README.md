# XSS Context Analyzer — Demo Fixtures

This folder contains intentionally vulnerable educational fixtures (`profile.jinja2` and `app.js`) for testing Wired Recon's SAST XSS context detection and deterministic OWASP remediation engine offline.

## Quick Demo

From the `cli/` directory:

```bash
python recon.py --no-banner --xss-code ./examples/xss_demo --xss-lang python
```

Export as SARIF v2.1.0 for CI/CD or GitHub Code Scanning:

```bash
python recon.py --no-banner --xss-code ./examples/xss_demo --xss-lang python -o xss_demo.sarif
```
