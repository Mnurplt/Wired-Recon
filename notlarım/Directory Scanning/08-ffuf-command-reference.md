# 8. ffuf — Practical Command Reference

> **One-sentence summary:** A clean, verified reference of **ffuf (Fuzz Faster U Fool)** commands for directory/file discovery, custom HTTP requests, multi-wordlist fuzzing, response matching/filtering, recursion, and structured output.

> [!NOTE]
> **What you will find in this reference:**
> - Primary use cases and core features of `ffuf`,
> - Copy-paste commands for basic scans, custom headers/methods, multiple wordlists, rate control, and filtering,
> - A quick flag reference table with verified `ffuf` syntax (correcting common cheat-sheet mix-ups like `-t`, `-p`, `-d`, and `-timeout`).

---

## 1. Purpose & Primary Use Cases

**ffuf (Fuzz Faster U Fool)** is an open-source, Go-based web fuzzer built for speed and flexibility. By placing the `FUZZ` placeholder anywhere in a request, testers can automate brute-forcing and discovery across multiple attack surfaces:

- **Directory & File Discovery:** Finds hidden folders, pages, backups, and static assets using wordlists.
- **Endpoint & API Enumeration:** Uncovers unlinked API routes and HTTP methods (`POST`, `PUT`, `DELETE`).
- **Virtual Host & Parameter Fuzzing:** Fuzzes `Host` headers, URL query parameters, and `POST` bodies.
- **High Performance & Automation:** Uses Go concurrency for fast scans and exports clean `json`, `csv`, `html`, or `md` output for reporting and tool chaining.

---

## 2. Core Scanning & HTTP Requests

```bash
# Show help menu
ffuf -h

# Basic directory scan
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt

# Specify HTTP method (e.g., POST, PUT, DELETE)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -X POST

# Send POST data with FUZZ placeholder
ffuf -u http://target.com/api/login -w /path/to/wordlist.txt -X POST -d "user=admin&pass=FUZZ"

# Set custom HTTP headers (e.g., Authorization or custom User-Agent)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -H "Authorization: Bearer <token>"
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -H "User-Agent: CustomAgent"

# Route requests through a proxy (e.g., Burp Suite) and follow redirects
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -x http://127.0.0.1:8080 -r
```

---

## 3. Multiple Wordlists & Recursion

```bash
# Use multiple wordlists with named keywords (default mode: clusterbomb)
ffuf -u "http://target.com/DIR/FILE" -w dirs.txt:DIR -w files.txt:FILE

# Enable recursive directory scanning with a maximum depth
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -recursion -recursion-depth 2

# Ignore comment lines (starting with #) in wordlists
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -ic
```

---

## 4. Matching & Filtering Responses

```bash
# Match only HTTP 200 responses (or use -mc all for every status code)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -mc 200
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -mc all

# Filter out noisy status codes
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -fc 403,404

# Filter by response size (-fs), line count (-fl), word count (-fw), or regex (-fr)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -fs 4242
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -fl 42
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -fw 1337
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -fr "Access Denied"

# Auto-calibrate filters automatically against baseline responses
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -ac
```

---

## 5. Rate Control, Output & Debugging

```bash
# Control concurrent threads (-t), delay in seconds (-p), and request timeout (-timeout)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -t 10 -p 0.5 -timeout 15

# Colorized (-c) and verbose (-v) output, or silent (-s) output for piping
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -c -v
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -s

# Save results to a file (formats: json, ejson, html, md, csv, ecsv, all)
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -o output.json -of json

# Stop automatically when >95% of responses return 403 Forbidden
ffuf -u http://target.com/FUZZ -w /path/to/wordlist.txt -sf
```

---

## 6. Quick Flag Reference Table

| Goal | Flag(s) | Example |
| --- | --- | --- |
| Target URL & placeholder | `-u` | `-u http://target.com/FUZZ` |
| Wordlist(s) | `-w` | `-w common.txt` or `-w a.txt:KEY1 -w b.txt:KEY2` |
| HTTP method & body | `-X`, `-d` | `-X POST -d "id=FUZZ"` |
| Headers & cookies | `-H`, `-b` | `-H "Authorization: Bearer <tok>" -b "session=abc"` |
| Proxy & redirects | `-x`, `-r` | `-x http://127.0.0.1:8080 -r` |
| Matchers (include) | `-mc`, `-ms`, `-mw`, `-ml`, `-mr` | `-mc 200,301` |
| Filters (exclude) | `-fc`, `-fs`, `-fw`, `-fl`, `-fr`, `-ac` | `-fc 404 -fs 512` or `-ac` |
| Recursion | `-recursion`, `-recursion-depth` | `-recursion -recursion-depth 2` |
| Speed & safety | `-t`, `-p`, `-timeout`, `-sf` | `-t 20 -p 0.2 -timeout 10` |
| Output | `-o`, `-of`, `-v`, `-s`, `-c` | `-o results.json -of json -c` |
