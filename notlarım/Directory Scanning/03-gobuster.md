# 3. Directory & File Scanning with Gobuster

> **One-sentence summary:** **Gobuster** is a fast, Go-based brute-force scanner whose `dir` mode discovers hidden directories and files by sending concurrent HTTP requests using a wordlist and filtering responses by status code or length.

> [!NOTE]
> **What you will learn in this note:**
> - How Gobuster's `dir` mode works and its key strengths,
> - The most useful `gobuster dir` flags for real-world and lab scans,
> - How to run a basic directory scan and read status codes (`200`, `301`, `403`),
> - How to search for specific file extensions (`-x` / `--extensions`) without noisy output.

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. Overview of Gobuster

Gobuster uses dictionary/brute-force attacks against a target web server to check which paths exist based on the server's HTTP responses.

Key strengths:
- **High speed:** Written in Go with efficient multi-threading.
- **Multiple modes:** Supports directory (`dir`), DNS (`dns`), virtual host (`vhost`), cloud bucket (`s3`, `gcs`), and basic fuzzing (`fuzz`) modes.
- **Flexible configuration:** Lets you customize threads, timeouts, cookies, custom headers, `User-Agent`, proxies, and response filters.

Basic syntax:
```bash
gobuster dir -u http://example.com -w /path/to/wordlist.txt
```

---

## 2. Essential `gobuster dir` Flags

| Flag | Long Form | Description |
| --- | --- | --- |
| `-u` | `--url` | Target URL to scan. |
| `-w` | `--wordlist` | Path to the wordlist file. |
| `-x` | `--extensions` | Comma-separated file extensions to append (e.g., `-x php,txt,bak`). |
| `-t` | `--threads` | Number of concurrent threads (default: `10`). |
| `-s` | `--status-codes` | Positive status codes to include (e.g., `200,204,301,302,307`). |
| `-b` | `--status-codes-blacklist` | Status codes to ignore (default: `404`). |
| — | `--exclude-length` | Ignore responses with specific body sizes (useful against custom soft-404 pages). |
| `-r` | `--follow-redirect` | Follow HTTP redirects automatically. |
| `-k` | `--no-tls-validation` | Skip TLS/SSL certificate verification (useful for self-signed lab certs). |
| `-H` | `--headers` | Add custom HTTP headers (e.g., `-H 'Authorization: Bearer ...'`). |
| `-c` | `--cookies` | Include cookies in requests (for authenticated scans). |
| `-a` | `--useragent` | Set a custom `User-Agent` string (default: `gobuster/3.6`). |
| `-d` | `--discover-backup` | Also search for common backup file extensions. |
| `-o` | `--output` | Save scan results to a file. |
| `-q` | `--quiet` | Hide the banner and extra noise. |
| `-v` | `--verbose` | Print every attempt, including missed paths. |

---

## 3. Directory Scanning Example

Using SecLists' `common.txt` wordlist against a lab target:

```bash
gobuster dir -u http://172.20.8.56 -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
```

Sample output:

```text
===============================================================
Gobuster v3.6
by OJ Reeves (@TheColonial) & Christian Mehlmauer (@firefart)
===============================================================
[+] Url:                     http://172.20.8.56
[+] Method:                  GET
[+] Threads:                 10
[+] Wordlist:                /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
[+] Negative Status codes:   404
[+] User Agent:              gobuster/3.6
[+] Timeout:                 10s
===============================================================
Starting gobuster in directory enumeration mode
===============================================================
/.hta                 (Status: 403) [Size: 276]
/.htaccess            (Status: 403) [Size: 276]
/.htpasswd            (Status: 403) [Size: 276]
/filemanager          (Status: 301) [Size: 316] [--> http://172.20.8.56/filemanager/]
/index.html           (Status: 200) [Size: 10701]
/server-status        (Status: 403) [Size: 276]
===============================================================
Finished
===============================================================
```

### Reading the Results
- **`200 OK` (`/index.html`):** Resource exists and is directly accessible.
- **`301 Moved Permanently` (`/filemanager`):** Redirects to `/filemanager/`, confirming an existing directory that should be investigated (and scanned further, since Gobuster is not recursive).
- **`403 Forbidden` (`/.htaccess`, `/server-status`):** The path exists or is protected by server rules, so direct access is denied.

---

## 4. File & Extension Scanning

To look for specific file types (such as `.php`, `.html`, `.txt`, or `.bak`), use the `-x` / `--extensions` flag:

```bash
gobuster dir -u http://172.20.8.56 -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt --extensions php
```

> [!TIP]
> **Avoid `-v` during normal scans:** Adding `-v` (`--verbose`) prints every failed attempt as a `Missed` line, which creates a lot of terminal noise. Run the command **without `-v`** when you only want to see discovered paths. You can also scan multiple extensions at once, for example `-x php,txt,bak`.
