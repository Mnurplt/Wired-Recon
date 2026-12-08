# 7. Feroxbuster — Practical Command Reference

> **One-sentence summary:** A categorized, copy-paste-ready reference of **Feroxbuster** commands covering installation, recursion control, response filtering, authenticated/API requests, proxy & replay workflows, performance tuning, and pipeline automation.

> [!NOTE]
> **What you will find in this reference:**
> - Primary use cases and core capabilities of Feroxbuster,
> - Categorized command recipes for real-world and lab scans (installation, filtering, auth/POST/JSON, proxies, rate limits, STDIN pipelines, and state recovery),
> - A quick summary table mapping common commands to expected behavior.

---

## 1. Purpose & Primary Use Cases

**Feroxbuster** is an open-source, Rust-based recursive content discovery tool that performs forced browsing by combining a target URL with wordlists to find hidden directories, files, backups, and unlinked endpoints.

- **Directory & File Discovery:** Brute-forces paths and extensions to expose hidden or forgotten resources.
- **Recursive Content Enumeration:** Automatically scans inside discovered directories across nested paths.
- **False Positive Reduction:** Filters noise by status code, size, word count, line count, regex, similarity (`--filter-similar-to`), and uniqueness (`--unique`).
- **Authenticated & API Requests:** Supports custom headers, cookies, query parameters, `POST` methods, JSON payloads, and raw HTTP request files.
- **Proxy & Replay Workflows:** Routes all traffic through HTTP/SOCKS proxies or forwards only interesting hits to a replay proxy (Burp Suite / OWASP ZAP).
- **Large-Target Automation:** Reads URLs from `STDIN`, runs parallel child scans, enforces rate/time limits, exports JSON/text output, and resumes interrupted scans via `.state` files.

---

## 2. Installation & Basics

```bash
# Install on Kali Linux
sudo apt update && sudo apt install -y feroxbuster

# Install on macOS (Homebrew)
brew install feroxbuster

# Show help, version, or self-update
feroxbuster -h
feroxbuster -V
feroxbuster --update
```

---

## 3. Core Scanning & Recursion Control

```bash
# Basic recursive directory scan
feroxbuster -u https://example.com -w /path/to/wordlist.txt

# Scan with file extensions
feroxbuster -u https://example.com -w /path/to/wordlist.txt -x php,html,js,txt

# Disable recursion (top-level only)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --no-recursion

# Limit recursion depth
feroxbuster -u https://example.com -w /path/to/wordlist.txt -d 2

# Force recursion on all found endpoints (still respects -d)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --force-recursion

# Append trailing slash to every request
feroxbuster -u https://example.com -w /path/to/wordlist.txt --add-slash

# Follow redirects / skip TLS verification (self-signed certs)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --redirects
feroxbuster -u https://example.com -w /path/to/wordlist.txt --insecure
```

---

## 4. Response Filtering (Noise Reduction)

```bash
# Hide specific status codes (deny list)
feroxbuster -u https://example.com -w /path/to/wordlist.txt -C 404,403

# Show only selected status codes (allow list)
feroxbuster -u https://example.com -w /path/to/wordlist.txt -s 200 301 302

# Filter out responses by byte size (-S), word count (-W), or line count (-N)
feroxbuster -u https://example.com -w /path/to/wordlist.txt -S 1234
feroxbuster -u https://example.com -w /path/to/wordlist.txt -W 42
feroxbuster -u https://example.com -w /path/to/wordlist.txt -N 10

# Filter by regular expression in body/headers
feroxbuster -u https://example.com -w /path/to/wordlist.txt --filter-regex "Access Denied"

# Filter pages similar to a known soft-404 / redirect page
feroxbuster -u https://example.com -w /path/to/wordlist.txt --filter-similar-to https://example.com/register

# Show only unique responses
feroxbuster -u https://example.com -w /path/to/wordlist.txt --unique
```

---

## 5. Authenticated, Custom & API Requests

```bash
# Custom header (e.g., Bearer token)
feroxbuster -u https://example.com -w /path/to/wordlist.txt -H "Authorization: Bearer <token>"

# Authenticated session cookie
feroxbuster -u https://example.com -w /path/to/wordlist.txt -b "session=<cookie_value>"

# Append query parameter to every request
feroxbuster -u https://example.com -w /path/to/wordlist.txt --query token=<value>

# Send POST requests or JSON request bodies
feroxbuster -u https://example.com/api/FUZZ -w /path/to/wordlist.txt -m POST
feroxbuster -u https://example.com/api/FUZZ -w /path/to/wordlist.txt --data-json '{"name":"test"}'

# Build requests from a saved raw HTTP request file
feroxbuster --request-file request.txt -w /path/to/wordlist.txt
```

---

## 6. Proxy & Replay Workflows

```bash
# Burp Suite shortcut (proxy http://127.0.0.1:8080 + --insecure)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --burp

# Custom HTTP proxy
feroxbuster -u https://example.com -w /path/to/wordlist.txt --proxy http://127.0.0.1:8080 --insecure

# Send only interesting status codes to a replay proxy (keeps Burp history clean)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --replay-proxy http://127.0.0.1:8080 --replay-codes 200 302 --insecure

# Route through a SOCKS5 proxy
feroxbuster -u https://example.com -w /path/to/wordlist.txt --proxy socks5h://127.0.0.1:9050
```

---

## 7. Performance, Rate Limits & Smart Modes

```bash
# Control threads, concurrent directory scans, and requests/sec
feroxbuster -u https://example.com -w /path/to/wordlist.txt --threads 30
feroxbuster -u https://example.com -w /path/to/wordlist.txt --scan-limit 2
feroxbuster -u https://example.com -w /path/to/wordlist.txt --rate-limit 25

# Timeout, total run-time cap, and max response body size (1 MB)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --timeout 10
feroxbuster -u https://example.com -w /path/to/wordlist.txt --time-limit 10m
feroxbuster -u https://example.com -w /path/to/wordlist.txt --response-size-limit 1048576

# Smart mode (--auto-tune + --collect-words + --collect-backups)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --smart

# Thorough mode (--smart + --collect-extensions + directory listing checks)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --thorough
```

---

## 8. Automation, Output & State Recovery

```bash
# Read target URLs from STDIN (pipeline-friendly)
cat targets.txt | feroxbuster --stdin --silent -s 200 301 302 --redirects

# Run parallel child scans from STDIN with auto-bail on excessive errors
cat targets.txt | feroxbuster --stdin --parallel 5 --auto-bail

# Save text or JSON output
feroxbuster -u https://example.com -w /path/to/wordlist.txt -o ferox-results.txt
feroxbuster -u https://example.com -w /path/to/wordlist.txt --json -o ferox-results.json

# Print only discovered URLs (for piping into other tools)
feroxbuster -u https://example.com -w /path/to/wordlist.txt --silent

# Resume an interrupted scan or disable .state file creation
feroxbuster --resume-from ferox-1606586780.state
feroxbuster -u https://example.com -w /path/to/wordlist.txt --no-state
```

---

## 9. Quick Reference Table

| Goal | Flag(s) | Example Output / Effect |
| --- | --- | --- |
| Basic scan | `-u <URL> -w <list>` | `200 GET 12l 42w 1234c https://example.com/admin` |
| Extensions | `-x php,js` | Appends `.php` and `.js` to wordlist entries |
| Depth / No recursion | `-d 2` / `--no-recursion` | Caps recursion depth or disables it |
| Filter noise | `-C 404,403` / `-S 1234` / `-W 42` / `-N 10` | Hides unwanted status codes, sizes, words, or lines |
| Soft-404 / duplicates | `--filter-similar-to <URL>` / `--unique` | Drops near-duplicate or repeated responses |
| Auth & API | `-H`, `-b`, `--query`, `-m POST`, `--data-json`, `--request-file` | Tests authenticated or JSON/POST endpoints |
| Burp / Replay | `--burp` / `--replay-proxy ... --replay-codes 200 302` | Proxies all traffic or replays only valid hits |
| Rate control | `--threads 30`, `--scan-limit 2`, `--rate-limit 25`, `--time-limit 10m` | Prevents `429` errors and bounds scan duration |
| Smart discovery | `--smart` / `--thorough` | Enables auto-tune, word/backup/extension collection |
| Pipelines & resume | `--stdin`, `--parallel 5`, `--silent`, `--json -o`, `--resume-from` | Automates multi-target scans and state recovery |
