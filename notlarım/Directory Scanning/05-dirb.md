# 5. Classic Directory & File Scanning with Dirb

> **One-sentence summary:** **Dirb** is a classic, C-based command-line scanner that comes pre-installed on most pentesting machines, includes a built-in ~4,600-word list, and performs recursive scanning by default.

> [!NOTE]
> **What you will learn in this note:**
> - What makes Dirb simple and convenient for quick scans,
> - Essential Dirb options and interactive hotkeys (`n`, `q`, `r`),
> - How to run default directory scans and interpret `Directory IS LISTABLE` warnings,
> - How to scan for specific file extensions with `-X` (note the leading dot).

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. Overview of Dirb

Dirb sends HTTP `GET` requests using a wordlist to discover hidden files, directories, and dynamic resources (such as CGI scripts).

Key characteristics:
- **Zero-config default wordlist:** If you omit the wordlist argument, Dirb automatically uses `/usr/share/dirb/wordlists/common.txt` (4,612 words).
- **Recursive by default:** When Dirb finds a directory, it automatically enters and scans it (disable with `-r`).
- **Directory listing detection:** Alerts you when a folder has directory indexing enabled (`Directory IS LISTABLE`) instead of wasting requests scanning it.

Basic syntax:
```bash
dirb <url_base> [<wordlist_file(s)>] [options]
```

---

## 2. Essential Options & Interactive Hotkeys

### Common Options

| Option | Description |
| --- | --- |
| `-X <ext>` | Append extension(s) to every word (include the dot, e.g., `-X .html,.php`). |
| `-x <file>` | Load extensions from a file. |
| `-r` | Disable recursive scanning. |
| `-R` | Interactive recursion (prompts before entering each directory). |
| `-N <code>` | Ignore responses with a specific HTTP status code. |
| `-f` | Fine-tune `404 NOT_FOUND` detection. |
| `-w` | Do not stop on `WARNING` messages (e.g., listable directories). |
| `-a <agent>` | Set a custom `User-Agent` header. |
| `-c <cookie>` | Include a cookie in HTTP requests. |
| `-H <header>` | Add a custom HTTP header. |
| `-u <user:pass>` | Use HTTP Basic Authentication. |
| `-p <proxy[:port]>` | Route traffic through a proxy (default port: `1080`). |
| `-z <ms>` | Add a delay in milliseconds between requests to avoid flooding the server. |
| `-o <file>` | Save output to a file. |
| `-S` | Silent mode (hide currently tested words). |

### Interactive Hotkeys (During a Scan)
- **`n`** — Skip the current directory and move to the next one.
- **`q`** — Stop the scan and save state (resume later with `-resume`).
- **`r`** — Show remaining scan statistics.

---

## 3. Directory Scanning Example

Running Dirb with only the target URL uses its built-in `common.txt` wordlist and automatically recurses into discovered directories:

```bash
dirb http://172.20.8.56/
```

Sample output:

```text
START_TIME: Fri Mar 22 14:54:08 2024
URL_BASE: http://172.20.8.56/
WORDLIST_FILES: /usr/share/dirb/wordlists/common.txt
GENERATED WORDS: 4612

---- Scanning URL: http://172.20.8.56/ ----
==> DIRECTORY: http://172.20.8.56/filemanager/
+ http://172.20.8.56/index.html (CODE:200|SIZE:10701)
+ http://172.20.8.56/server-status (CODE:403|SIZE:276)

---- Entering directory: http://172.20.8.56/filemanager/ ----
==> DIRECTORY: http://172.20.8.56/filemanager/assets/
+ http://172.20.8.56/filemanager/index.php (CODE:200|SIZE:11558)

---- Entering directory: http://172.20.8.56/filemanager/assets/ ----
(!) WARNING: Directory IS LISTABLE. No need to scan it.
    (Use mode '-w' if you want to scan it anyway)

END_TIME: Fri Mar 22 14:54:24 2024
DOWNLOADED: 9224 - FOUND: 3
```

> [!NOTE]
> When Dirb reports `Directory IS LISTABLE`, the web server has **Directory Listing (Auto-Index)** enabled. You can simply open that URL in a browser to see all files inside directly—which is also a common misconfiguration finding during a pentest.

---

## 4. File & Extension Scanning

Use `-X` to search for files with a specific extension such as `.html`:

```bash
dirb http://172.20.8.56/ -X .html
```

Sample output:

```text
EXTENSIONS_LIST: (.html) | (.html) [NUM = 1]
GENERATED WORDS: 4612

---- Scanning URL: http://172.20.8.56/ ----
+ http://172.20.8.56/index.html (CODE:200|SIZE:10701)

DOWNLOADED: 4612 - FOUND: 1
```

> [!IMPORTANT]
> **Syntax difference to remember:** Unlike Gobuster (`-x php`) and Feroxbuster (`-x php`), **Dirb requires a leading dot** with `-X` (e.g., `-X .html` or `-X .php,.bak`).
