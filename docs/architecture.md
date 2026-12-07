# Architecture — Wired Recon

This document describes the architecture, module boundaries, concurrency model, and security design of **Wired Recon** ([`Mnurplt/Wired-Recon`](https://github.com/Mnurplt/Wired-Recon)), matching the roadmap in [`IMPLEMENTATION_PLAN.md`](../IMPLEMENTATION_PLAN.md).

---

## 1. System Overview

Wired Recon is a modular, pure-Python asynchronous reconnaissance CLI (`wired-recon` / `recon.py`) built on `asyncio`. Every scan module shares a central configuration dataclass (`ReconConfig`), Rich terminal logger (`core/logger.py`), and unified offline report renderers (`core/report.py`).

```text
+-------------------------------------------------------------------+
|               CLI Entry (recon.py / wired-recon)                  |
|  - Target parsing (domain, IPv4/IPv6, scheme, custom HTTP port)   |
|  - Mode flags (-p, --subdomains, --dirs, --vhosts, --all)         |
|  - HTTP tuning (--insecure, --delay, --retries, per-module WL)    |
|  - Rich help & manual (--help / --man via core/help.py)           |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                        Core Layer (core/)                         |
|  - core/config.py : ReconConfig dataclass & get_http_base_url()   |
|  - core/logger.py : Rich console, tables, Unicode-safe logging    |
|  - core/help.py   : Rich help screen and Unix-style manual        |
|  - core/report.py : Offline JSON, HTML, and Markdown renderers    |
+---------------------------------+---------------------------------+
                                  |
        +-------------------------+-------------------------+
        |                         |                         |
        v                         v                         v
+---------------+       +-------------------+     +-----------------+
| L4 Transport  |       |   L7 DNS / OSINT  |     |     L7 HTTP     |
| port_scanner  |       | subdomain_scanner |     | dir_scanner     |
| (TCP + Banner)|       | (DNS + crt.sh)    |     | vhost_scanner   |
+-------+-------+       +---------+---------+     +--------+--------+
        |                         |                        |
        |   --all pipeline derives web targets/ports       |
        +-------------------------+------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|      Offline Report Export (-o / --format json|html|markdown)     |
+-------------------------------------------------------------------+
```

---

## 2. Repository Structure

The repository cleanly separates the engineering project from internship lab write-ups and security research:

```text
Wired-Recon/
├── README.md                         # Project & internship portfolio overview
├── IMPLEMENTATION_PLAN.md            # Roadmap, tech stack, success criteria & task plan
├── pyproject.toml                    # Package metadata (wired-recon script) & ruff config
├── requirements.txt                  # Runtime dependencies
├── requirements-dev.txt              # Development & CI dependencies (pytest, ruff)
├── Dockerfile                        # Non-root container image (python:3.13-slim)
├── .dockerignore                     # Container build exclusions
├── .gitattributes                    # Consistent LF line endings
├── .gitignore                        # Cache, venv, and report exclusions
├── .github/workflows/tests.yml       # CI pipeline (ruff lint + pytest matrix 3.9–3.13)
├── recon.py                          # CLI entry point and async orchestrator
├── core/                             # Configuration, logging, help text, and report renderers
│   ├── __init__.py
│   ├── config.py                     # ReconConfig dataclass, defaults, IPv6-aware URL builder
│   ├── help.py                       # --help and --man screens
│   ├── logger.py                     # Rich logging and table helpers
│   └── report.py                     # Offline HTML and Markdown renderers (+ JSON export)
├── modules/                          # Asynchronous scan modules
│   ├── __init__.py
│   ├── port_scanner.py               # L4 TCP connect scan, IPv6 resolution, HTTP/TLS banners
│   ├── subdomain_scanner.py          # L7 DNS brute-force, wildcard filtering, crt.sh OSINT
│   ├── dir_scanner.py                # L7 HTTP directory/file fuzzer & Soft-404 baseline
│   └── vhost_scanner.py              # L7 Virtual Host header fuzzer & baseline similarity
├── wordlists/                        # Built-in default candidate lists
│   ├── __init__.py
│   ├── common_dirs.txt
│   ├── common_subdomains.txt
│   └── common_vhosts.txt
├── tests/                            # Offline unit tests (no live network traffic)
│   ├── test_dir_scanner.py
│   ├── test_port_scanner.py
│   ├── test_recon.py
│   ├── test_reports.py
│   ├── test_subdomain_scanner.py
│   └── test_vhost_scanner.py
├── docs/                             # Architecture and code-walkthrough notes
│   ├── architecture.md               # This document
│   └── code-structure/               # Annotated module walkthroughs
├── labs/                             # Hands-on security lab write-ups (PortSwigger)
└── research/                         # Vulnerability research notes and audit reports
```

---

## 3. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Runtime** | Python >= 3.9 (CI matrix `3.9`–`3.13`) | `asyncio`, `dataclasses`, `ipaddress`, `pathlib`, `json` |
| **HTTP Client** | `aiohttp >= 3.9.0` | Connection-pooled async HTTP/HTTPS scans, retries, `crt.sh` queries |
| **DNS Resolver** | `dnspython >= 2.6.0` | Async `A` / `CNAME` resolution and wildcard DNS detection |
| **Terminal UI** | `rich >= 13.7.0` | Banner/intro, progress bars, tables, markup escaping |
| **Packaging & Lint** | `setuptools`, `ruff` | Global `wired-recon` console script (`pipx` / `pip install -e .`) and lint rules |
| **Testing & CI** | `pytest`, GitHub Actions | Offline unit tests across Python `3.9`–`3.13` + `ruff check .` |
| **Containerization** | Docker (`python:3.13-slim`) | Unprivileged `reconuser` execution |

---

## 4. Concurrency, Reliability & Security Design

1. **Bounded Concurrency (`asyncio.Semaphore`)**
   - `ReconConfig.concurrency_limit` defaults to `100` (validated `>= 1` and capped at `1000` in CLI) to prevent socket exhaustion across Windows and Linux.
2. **HTTP Tuning & Connection Pooling**
   - `dir_scanner.py` and `vhost_scanner.py` use `aiohttp` `TCPConnector` pooling with configurable `--timeout`, `--delay`, `--retries`, and `--insecure` TLS verification toggle.
   - `ReconConfig.get_http_base_url()` handles IPv6 bracket formatting and custom HTTP/HTTPS ports cleanly.
3. **False-Positive Filtering**
   - **Subdomains:** Resolves randomized labels to detect wildcard DNS before brute-forcing.
   - **Directories:** Fingerprints non-existent paths (`fetch_soft404_baseline`) to filter Soft-404 responses and avoids combinatorial extension explosion on dotted/hidden paths.
   - **Virtual Hosts:** Compares responses against a default-host baseline using similarity threshold (`vhost_similarity_threshold: 0.95`).
4. **Input & Output Safety**
   - `parse_ports()` validates TCP ports (`1–65535`) and ranges (`start <= end`).
   - External banners, headers, and titles are escaped via `rich.markup.escape` in terminal output and `html.escape` in HTML reports (`core/report.py`).
   - Report exporters (`json`, `html`, `markdown`) run completely offline against already-collected scan results.
