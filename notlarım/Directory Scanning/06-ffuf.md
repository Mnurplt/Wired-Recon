# 6. Web Fuzzing & Content Discovery with ffuf

> **One-sentence summary:** **ffuf (Fuzz Faster U Fool)** is an ultra-fast, Go-based web fuzzer that replaces the `FUZZ` keyword anywhere in an HTTP request—making it ideal for directory scanning, extension discovery, file enumeration, and parameter value fuzzing.

> [!NOTE]
> **What you will learn in this note:**
> - How the `FUZZ` keyword works and essential `ffuf` matcher/filter flags,
> - How to run directory scans with `ffuf`,
> - How to discover which file extensions a site uses (`indexFUZZ` + `web-extensions.txt`),
> - How to scan for specific file types (`FUZZ.html`) and fuzz parameter values (`?key=FUZZ` + `-fs`).

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. Overview of ffuf

Unlike single-purpose directory scanners, **ffuf** is a flexible web fuzzer. You place the `FUZZ` placeholder in the URL path, extension, query parameter, `Host` header, or `POST` body, and `ffuf` tests every line of your wordlist in that position.

Basic syntax:
```bash
ffuf -u http://example.com/FUZZ -w /path/to/wordlist.txt
```

> [!IMPORTANT]
> Always include the **`FUZZ`** keyword where you want payloads injected (unless you define custom keywords with `-w wordlist.txt:KEYWORD`).

---

## 2. Essential ffuf Options

| Category | Flag | Description |
| --- | --- | --- |
| **Target & HTTP** | `-u <URL>` | Target URL containing `FUZZ`. |
| | `-w <FILE>` | Wordlist path (optional custom keyword: `-w list.txt:PARAM`). |
| | `-X <METHOD>` | HTTP method (default: `GET`). |
| | `-H <HEADER>` | Custom HTTP header (repeatable, e.g., `-H "Host: FUZZ"`). |
| | `-d <DATA>` | `POST` request body data. |
| | `-b <COOKIE>` | Cookie string (`"NAME1=VAL1; NAME2=VAL2"`). |
| | `-r` | Follow HTTP redirects. |
| | `-recursion` / `-recursion-depth` | Enable recursive scanning (URL must end with `FUZZ`). |
| **Matchers (Include)** | `-mc <CODES>` | Match status codes or `all` (default: `200,204,301,302,307,401,403`). |
| | `-ms` / `-mw` / `-ml` / `-mr` | Match by response size (`-ms`), words (`-mw`), lines (`-ml`), or regex (`-mr`). |
| **Filters (Exclude)** | `-fc <CODES>` | Filter out status codes (e.g., `-fc 403,404`). |
| | `-fs` / `-fw` / `-fl` / `-fr` | Filter out by response size (`-fs`), words (`-fw`), lines (`-fl`), or regex (`-fr`). |
| **General & Output** | `-t <N>` | Concurrent threads (default: `40`). |
| | `-p <SEC>` | Delay between requests (e.g., `-p 0.1` or range `-p 0.1-1.0`). |
| | `-ac` | Auto-calibrate filters to automatically ignore noisy baseline/wildcard responses. |
| | `-c` / `-v` / `-s` | Colorized (`-c`), verbose with full URLs (`-v`), or silent (`-s`) output. |
| | `-o <FILE>` / `-of <FMT>` | Save output (`json`, `csv`, `html`, `md`, or `all`). |

---

## 3. Directory Scanning Example

Using `common.txt` with `FUZZ` in the URL path:

```bash
ffuf -u http://172.20.3.144/FUZZ -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
```

Sample output:

```text
 :: Method           : GET
 :: URL              : http://172.20.3.144/FUZZ
 :: Wordlist         : FUZZ: /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt
 :: Threads          : 40
 :: Matcher          : Response status: 200,204,301,302,307,401,403
________________________________________________

.hta                    [Status: 403, Size: 277, Words: 20, Lines: 10]
.htaccess               [Status: 403, Size: 277, Words: 20, Lines: 10]
.htpasswd               [Status: 403, Size: 277, Words: 20, Lines: 10]
filemanager             [Status: 301, Size: 318, Words: 20, Lines: 10]
index.html              [Status: 200, Size: 10701, Words: 3427, Lines: 369]
server-status           [Status: 403, Size: 277, Words: 20, Lines: 10]
:: Progress: [4713/4713] :: Job [1/1] :: Errors: 0 ::
```

---

## 4. Discovering File Extensions (`indexFUZZ`)

Before brute-forcing files, it helps to know which technology/extensions the server uses (e.g., `.php` on Apache, `.asp`/`.aspx` on IIS). Instead of guessing, you can test `indexFUZZ` against SecLists' `web-extensions.txt` (which contains `.php`, `.html`, `.asp`, `.aspx`, `.jsp`, `.txt`, `.bak`, etc.):

```bash
ffuf -u http://172.20.3.144/indexFUZZ -w /root/Desktop/misc/SecLists/Discovery/Web-Content/web-extensions.txt
```

Because `web-extensions.txt` entries already start with a dot (e.g., `.html`, `.php`), placing `FUZZ` directly after `index` tests `index.html`, `index.php`, `index.aspx`, and so on.

---

## 5. File & Page Scanning (`FUZZ.html`)

Once you know the target serves `.html` (or `.php`) pages, append the extension after `FUZZ`:

```bash
ffuf -u http://172.20.3.144/FUZZ.html -w /root/Desktop/misc/SecLists/Discovery/Web-Content/common.txt -v
```

*(Alternatively, `ffuf` also supports `-e .html,.php` to automatically test multiple extensions against `FUZZ`.)*

---

## 6. Parameter Value Fuzzing (`?key=FUZZ`)

`ffuf` is not limited to paths—it can also fuzz query parameters or `POST` fields. For example, to brute-force a numeric `key` parameter from `1` to `10000`:

1. Generate the numeric wordlist with `seq`:
   ```bash
   seq 1 10000 > keys.txt
   ```
2. Run an initial test (or observe the baseline response size for invalid keys) and filter out that repetitive size with **`-fs`**:
   ```bash
   ffuf -u "http://172.20.3.144/index.php?key=FUZZ" -w keys.txt -fs <baseline_size>
   ```

> [!TIP]
> Whenever invalid guesses all return `HTTP 200` with the exact same error message length, filtering by size (`-fs`), word count (`-fw`), or using auto-calibration (`-ac`) immediately isolates the single valid response.
