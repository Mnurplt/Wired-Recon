# 4. Recursive Content Discovery with Feroxbuster

> **One-sentence summary:** **Feroxbuster** is a high-speed, Rust-based recursive content discovery tool that automatically scans discovered directories, extracts links from responses, and filters out wildcard noise out of the box.

> [!NOTE]
> **What you will learn in this note:**
> - Why Feroxbuster stands out (Rust speed, automatic recursion, link extraction, wildcard auto-filtering),
> - The most practical Feroxbuster flags for scanning, filtering, rate control, and Burp integration,
> - How to run directory and file-extension scans and read Feroxbuster's output (`lines`, `words`, `chars`).

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. Overview of Feroxbuster

Feroxbuster is a command-line content discovery tool written in **Rust**. Compared to simpler directory brute-forcers, it automates several repetitive tasks by default:

- **High performance:** Rust concurrency allows fast scanning (default: `50` threads).
- **Automatic recursion:** When it discovers a directory (e.g., `/filemanager/`), it automatically scans inside it up to the configured depth (default: `4`).
- **Link extraction:** Parses HTML and JavaScript responses to discover additional paths automatically.
- **Wildcard auto-filtering:** Detects and filters out repetitive wildcard/soft-404 responses automatically.

Basic syntax:
```bash
feroxbuster -u <URL> -w <wordlist>
```

---

## 2. Essential Feroxbuster Flags

| Category | Flag | Description |
| --- | --- | --- |
| **Target & Input** | `-u, --url <URL>` | Target URL to scan. |
| | `-w, --wordlist <FILE>` | Path (or URL) to the wordlist. |
| | `--resume-from <STATE_FILE>` | Resume an interrupted scan from a saved `.state` file. |
| **Extensions & Requests** | `-x, --extensions <EXT>` | Append file extensions (flexible syntax: `-x php,txt` or `-x php -x js`). |
| | `-H, --headers <HEADER>` | Add custom HTTP headers. |
| | `-b, --cookies <COOKIE>` | Include cookies in requests. |
| | `-k, --insecure` | Skip TLS certificate verification. |
| | `-r, --redirects` | Follow HTTP redirects. |
| **Recursion & Rate Control** | `-n, --no-recursion` | Disable recursive scanning (scan only the top level). |
| | `-d, --depth <N>` | Maximum recursion depth (default: `4`; `0` = unlimited). |
| | `-t, --threads <N>` | Number of concurrent threads (default: `50`). |
| | `-L, --scan-limit <N>` | Limit concurrent directory scans (use `-L 1` if hitting `429 Too Many Requests`). |
| | `--rate-limit <N>` | Maximum requests per second per directory. |
| | `--auto-tune` / `--auto-bail` | Automatically slow down or stop a scan when excessive errors occur. |
| **Response Filtering** | `-s, --status-codes <CODES>` | Only show specific status codes (allow list). |
| | `-C, --filter-status <CODES>` | Hide specific status codes (deny list, e.g., `-C 403 404`). |
| | `-S, --filter-size <SIZE>` | Hide responses matching a specific byte size. |
| | `-W` / `-N` / `-X` | Filter by word count (`-W`), line count (`-N`), or regex (`-X`). |
| | `--filter-similar-to <URL>` | Filter out pages similar to a known soft-404 page. |
| **Proxy & Output** | `--burp` | Route traffic through Burp Suite (`http://127.0.0.1:8080`) with `-k`. |
| | `--burp-replay` | Send only **unfiltered** (valid) hits to Burp Suite instead of all scan traffic. |
| | `-o, --output <FILE>` | Save results to a file (combine with `--json` for JSON output). |
| | `--silent` / `-q, --quiet` | Print only URLs (`--silent`, ideal for piping) or hide progress bars (`-q`). |

---

## 3. Directory Scanning Example

Running a standard recursive scan with SecLists' `common.txt`:

```bash
feroxbuster -u http://172.20.8.56 -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
```

Sample output:

```text
───────────────────────────┬──────────────────────
 🎯  Target Url            │ http://172.20.8.56/
 🚀  Threads               │ 50
 📖  Wordlist              │ /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
 👌  Status Codes          │ All Status Codes!
 💥  Timeout (secs)        │ 7
 🦡  User-Agent            │ feroxbuster/2.10.2
 🔎  Extract Links         │ true
 🏁  HTTP methods          │ [GET]
 🔃  Recursion Depth       │ 4
───────────────────────────┴──────────────────────
403      GET       10l       20w      276c http://172.20.8.56/.htaccess
403      GET       10l       20w      276c http://172.20.8.56/.htpasswd
301      GET       10l       20w      316c http://172.20.8.56/filemanager => http://172.20.8.56/filemanager/
200      GET      369l     3427w    10701c http://172.20.8.56/index.html
403      GET       10l       20w      276c http://172.20.8.56/server-status
```

### Reading Output Columns
Each result line shows:
- **Status code & method** (e.g., `200 GET`, `301 GET`, `403 GET`),
- **Response metrics:** lines (`369l`), words (`3427w`), and characters/bytes (`10701c`)—useful for spotting identical error pages and building `-S`, `-W`, or `-N` filters,
- **Discovered URL** (and redirect target with `=>` when applicable).

---

## 4. File & Extension Scanning

Use `-x` to test specific file extensions such as `.php`:

```bash
feroxbuster -u http://172.20.8.56 -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt -x php
```

> [!TIP]
> **Practical extras for real assessments:**
> - Use `--scan-limit 1 --auto-tune` if the target starts returning `429 Too Many Requests` or timeouts during recursive scans.
> - Use `--burp-replay` when you want only valid findings recorded in Burp Suite's Site Map without flooding your proxy history with thousands of `404` requests.
> - Use `--smart` to enable `--auto-tune`, `--collect-words`, and `--collect-backups` together.
