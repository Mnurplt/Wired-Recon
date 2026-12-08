# 1. Directory Scanning Fundamentals & Core Tools

> **One-sentence summary:** Directory scanning (content discovery) is an early reconnaissance technique that uses wordlists and automated HTTP requests to uncover hidden or forgotten files, folders, and misconfigurations on web applications.

> [!NOTE]
> **What you will learn in this note:**
> - What directory scanning, content discovery, and fuzzing mean in web security testing,
> - How wordlists (especially **SecLists**) work and why starting with `common.txt` is practical,
> - Why thread counts matter and how to handle `429 Too Many Requests` rate limits,
> - The core differences, strengths, and basic usage of **Gobuster**, **ffuf**, **Dirb**, and **Feroxbuster**.

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. Core Concepts & Terminology

### Directory Scanning
**Directory scanning** is a technique used to map the folder and file structure of a web application. Security professionals use it during penetration tests to find exposed admin panels, backup files, configuration files, or forgotten endpoints that are not linked in the normal user interface.

### Content Discovery
**Content discovery** is a broader part of the information-gathering phase. Its goal is to find hidden, unlinked, or forgotten resources on a target web application—including directories, pages, scripts, API routes, and static files.

### Fuzzing
**Fuzzing** is a general technique for discovering vulnerabilities or unexpected behavior by sending a large number of automated inputs (either from a wordlist or generated randomly) to a target and observing how the application responds.

Examples of fuzzing in web testing:
- Testing common file and folder names from a wordlist against a website to see which ones exist.
- Sending varied or malformed inputs to a login form or parameter to observe error handling and edge-case behavior.

---

## 2. Wordlists & SecLists

Directory scanners rely on **wordlists** (similar to dictionary attacks for passwords). While wordlists cannot easily guess completely random or unique resource names, they usually reveal a large portion of a web application's real structure.

Instead of building wordlists from scratch, testers use well-maintained public collections—most notably **[SecLists](https://github.com/danielmiessler/SecLists)** on GitHub. SecLists organizes wordlists by task (web content discovery, DNS subdomains, usernames, passwords, fuzzing payloads, etc.).

- **Lab environment path:** `/root/Desktop/misc/SecLists`
- **Recommended starting list:** `/root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt` (~4,700 entries). It covers the most frequent file and directory names, finishes quickly, and is sufficient for most initial scans and lab exercises.

### Thread Count & Rate Limiting (`429 Too Many Requests`)

> [!IMPORTANT]
> Tools like **Gobuster**, **ffuf**, and **Feroxbuster** send multiple concurrent requests using threads/workers. Increasing the thread count (`-t`) does **not** always make a scan faster:
> - The target server may slow down or drop connections.
> - Excessive requests can trigger rate limiting (`HTTP 429 Too Many Requests`), causing you to miss valid paths.
> - Default thread values are usually enough for lab environments. Because **Feroxbuster** scans discovered directories recursively at the same time, if you see `429` responses, add `--scan-limit 1` so it scans one directory at a time.

---

## 3. Popular Directory Scanning Tools

### Quick Comparison

| Tool | Language | Recursive Scanning | Main Strength | Basic Command |
| --- | --- | :---: | --- | --- |
| **Gobuster** | Go | No | Fast multi-mode brute-forcing (dirs, DNS, vhosts, cloud buckets) | `gobuster dir -u <url> -w <wordlist>` |
| **ffuf** | Go | Optional (`-recursion`) | Very fast, flexible general-purpose web fuzzer (`FUZZ` keyword) | `ffuf -u http://target.com/FUZZ -w <wordlist>` |
| **Dirb** | C | Yes (default) | Simple classic scanner with built-in ~4,600-word list | `dirb <url_base> [<wordlist>] [options]` |
| **Feroxbuster** | Rust | Yes (default) | Very fast, automatic recursive discovery, rich filtering options | `feroxbuster -u <url> -w <wordlist>` |

---

### 3.1. Gobuster
**Gobuster** is a fast, Go-based command-line brute-force tool with strong concurrency support. Its main limitation is that it **does not support recursive directory scanning** natively.

General syntax:
```bash
gobuster <mode> [options]
```

Common **Gobuster modes**:

| Mode | Purpose |
| --- | --- |
| `dir` | Classic directory and file brute-forcing on web servers. |
| `dns` | DNS subdomain brute-forcing (includes wildcard handling). |
| `vhost` | Virtual host discovery on a target web server (distinct from DNS brute-forcing). |
| `s3` | Enumerating public Amazon S3 buckets and checking their contents. |
| `gcs` | Enumerating public Google Cloud Storage buckets. |
| `fuzz` | Basic fuzzing by replacing the `FUZZ` keyword in a request. |
| `tftp` | Brute-forcing filenames on TFTP servers. |

---

### 3.2. ffuf (Fuzz Faster U Fool)
**ffuf** is an open-source, Go-based web fuzzer designed for speed and flexibility. You place the `FUZZ` keyword wherever you want payloads from your wordlist to be injected, and `ffuf` analyzes the responses to highlight valid hits.

Common use cases:
- Directory and file discovery
- Virtual host (`Host` header) discovery
- `GET` parameter fuzzing
- `POST` body data fuzzing

Basic syntax:
```bash
ffuf -u http://target.com/FUZZ -w <wordlist>
```

---

### 3.3. Dirb
**Dirb** is a classic, open-source web content scanner that checks for common server folders, admin pages, backups, and configuration files by sending HTTP requests and inspecting status codes.

- Ships with a built-in default wordlist of roughly **4,600 words** (useful when you want a quick scan without specifying an external list).

Basic syntax:
```bash
dirb <url_base> [<wordlist_file(s)>] [options]
```

---

### 3.4. Feroxbuster
**Feroxbuster** is a high-performance content discovery tool written in **Rust**. It excels at **automatic recursive scanning**—when it finds a valid directory, it automatically starts scanning inside it. It also supports customizing threads, wordlists, `User-Agent` headers, cookies, and response filters.

Basic syntax:
```bash
feroxbuster -u <url> -w <wordlist>
```
