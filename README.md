# WIRED RECON

### ワイヤード・リコン

[![Tests](https://github.com/Mnurplt/Wired-Recon/actions/workflows/tests.yml/badge.svg)](https://github.com/Mnurplt/Wired-Recon/actions/workflows/tests.yml)

Wired Recon is a Python command-line tool for authorized network reconnaissance, developed alongside hands-on security labs and vulnerability research as part of a software & security engineering internship. It runs asynchronous TCP port checks and selected web/DNS modules. Scans make network requests; use them only on systems you own or are explicitly authorized to assess.

## Internship Portfolio Overview

This repository organizes all internship work into clear, verifiable categories:

| Category | Location | Contents |
|---|---|---|
| **CLI Application** | [`cli/recon.py`](cli/recon.py), [`cli/core/`](cli/core/), [`cli/modules/`](cli/modules/), [`cli/tests/`](cli/tests/) | Async reconnaissance CLI (`wired-recon`), offline report renderers, Docker & CI |
| **Web Landing Page** | [`web/`](web/) | Static landing page (`index.html`, `styles.css`, `app.js`) deployed via GitHub Pages |
| **Architecture & Roadmap** | [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md), [`docs/architecture.md`](docs/architecture.md), [`docs/code-structure/`](docs/code-structure/) | System architecture, tech stack, success criteria, module walkthroughs |
| **Security Labs** | [`labs/`](labs/README.md) | Hands-on PortSwigger (Blind SQLi, DOM XSS) & Hackviser exercise write-ups |
| **Vulnerability Research** | [`research/`](research/README.md) | In-depth XSS context and payload analysis notes |

## Features

- **TCP ports:** connect checks and best-effort service/banner identification.
- **Subdomains:** DNS wordlist resolution with wildcard filtering and passive Certificate Transparency lookups through crt.sh when subdomain mode runs.
- **Directories:** HTTP requests for wordlist paths and configured file extensions.
- **Virtual hosts:** HTTP `Host` header requests compared with a baseline response.
- **XSS context detection & deterministic remediation:** hybrid DAST (`--xss-url` canary reflection + character filter probing + CSP/`nosniff` header analysis) and SAST (`--xss-code` context-aware template & DOM sink scanning) with OWASP-aligned fix recommendations. See [`docs/xss-context-engine/architecture.md`](docs/xss-context-engine/architecture.md).
- **Concurrency and timeout controls:** asynchronous semaphores and configurable request timeouts.
- **Reports:** JSON, HTML, Markdown, and SARIF v2.1.0 output from results already collected by the selected scans. HTML, Markdown, and SARIF are rendered locally and make no additional network requests.

The directory and virtual-host modules are active HTTP scans. `--all` runs all four scan modules. With no scan mode selected, the CLI runs the default `top20` TCP port check.

## Requirements and installation

Python 3.9 or newer is required.

### Global command (available from any directory)

For a command that works without activating a project virtual environment, install with `pipx`. Install `pipx` if needed:

On Windows PowerShell:

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
```

On Ubuntu, install `pipx` with the system package manager; on macOS, use Homebrew:

```bash
sudo apt install pipx       # Ubuntu
brew install pipx           # macOS
pipx ensurepath
```

Open a new terminal after `ensurepath`, then install Wired Recon directly from the repository:

```text
pipx install "git+https://github.com/Mnurplt/Wired-Recon.git#subdirectory=cli"
```

The `wired-recon` command is then available from any working directory. Upgrade it with `pipx upgrade wired-recon`.

### Install from a local checkout

For development, install runtime dependencies in a project virtual environment from the `cli/` directory:

Linux or macOS:

```bash
cd cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

In Windows PowerShell:

```powershell
cd cli
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

On Linux, `python3` is provided by the operating system. A system-level `python` alias (for example, the distro's `python-is-python3` package) is optional and is not a project dependency; after activating the virtual environment, use its `python` command as shown above.
When using this virtual environment, activate it in each terminal session; `wired-recon` can then be called from any current working directory. For development and tests, also install `requirements-dev.txt`.

## Uninstall

If installed globally with `pipx`, run this from any directory:

```bash
pipx uninstall wired-recon
```

If installed in the project's virtual environment, remove it from the repository root:

On Linux or macOS:

```bash
.venv/bin/python -m pip uninstall wired-recon
```

In Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip uninstall wired-recon
```

This removes the installed package and its `wired-recon` command, but leaves the source checkout and virtual environment in place. To remove the dedicated virtual environment and its dependencies as well, delete the `.venv` directory after uninstalling.

If you separately installed the optional Windows global launcher, also delete `%LOCALAPPDATA%\WiredRecon\bin\wired-recon.cmd` and remove `%LOCALAPPDATA%\WiredRecon\bin` from your user `PATH`. The `pip uninstall` command does not remove that launcher.

## CLI

```text
wired-recon --help
wired-recon --man
wired-recon --version
```

Run `wired-recon` without arguments to see the startup banner and enter a target interactively. The default action is the `top20` TCP port check. You can also pass a target directly. Add `--no-banner` to skip the startup animation and banner for one run:

```bash
wired-recon -t <authorized-target> --ports 80,443 --no-banner
```

The full-screen 0/1 animation runs once on the first interactive launch in each terminal session. Further runs from that same terminal show the static banner; opening a new terminal session plays the animation again. `--no-banner` skips both the animation and banner for one run.

Use a target that you are authorized to assess:

```bash
wired-recon -t <authorized-target> --ports 80,443
wired-recon -t <authorized-target> --subdomains
wired-recon -t <authorized-target> --dirs
wired-recon -t <authorized-target> --vhosts
wired-recon -t <authorized-target> --all --concurrency 100
```

`--ports` accepts `top20`, `top100`, comma-separated ports, and inclusive ranges (for example `80,443` or `8000-8100`). Ports must be in the TCP range 1–65535. Concurrency must be at least 1; values above 1000 are capped with a warning.

HTTP scanning and wordlist options:

- `--insecure`: allow self-signed or unverified TLS certificates in HTTP scans.
- `--delay <seconds>`: add a delay between HTTP requests (default `0.0`).
- `--retries <count>`: set retry attempts for transient HTTP errors (default `1`).
- `--subdomains-wordlist <path>`, `--dirs-wordlist <path>`, `--vhosts-wordlist <path>`: override the wordlist per scan module (falling back to `--wordlist` or the built-in wordlists).

Pass `-o`/`--output` to save results. JSON is the default; `.html`, `.md`, and `.markdown` extensions select HTML or Markdown automatically. `--format json|html|markdown` can select a format explicitly. The exporters only format the scan results already held by the program; they do not initiate network activity.

## Tests

Run the local, offline tests from the `cli/` directory with:

```bash
cd cli
python -m pytest
```

They cover port-specification parsing, CLI help/version/manual behavior, target argument validation, the scan modules (port, subdomain, directory, and virtual-host scanners), and report rendering. The tests do not perform live scans or send network traffic.

## Repository layout

```text
cli/                  Python CLI application (recon.py, core/, modules/, wordlists/, tests/, Dockerfile)
web/                  Static landing page for GitHub Pages (index.html, styles.css, app.js)
docs/                 System architecture guide (architecture.md) and code walkthroughs
labs/                 Hands-on PortSwigger & Hackviser security lab write-ups
research/             Vulnerability research notes
IMPLEMENTATION_PLAN.md Project roadmap, tech stack, and success criteria
```
