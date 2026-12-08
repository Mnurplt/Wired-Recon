# 9. Benchmark Comparison: Wired Recon vs. Feroxbuster (`startours.hv`)

> **One-sentence summary:** A practical side-by-side comparison of **Wired Recon** and **Feroxbuster** against the Hackviser lab target (`startours.hv`), highlighting differences in discovery coverage, redirect transparency, recursion, link extraction, and output format.

> [!NOTE]
> **Test Environment:**
> - **Target:** `http://startours.hv/` (Hackviser Directory Scanning Lab VM via OpenVPN)
> - **Tools Compared:** Wired Recon (`concurrency: 100`) vs. Feroxbuster v2.14.0 (`threads: 50`, `SecLists/Discovery/Web-Content/common.txt`, `extract_links: true`, `depth: 4`)

---

## 1. Configuration Summary

| Setting | Wired Recon | Feroxbuster |
| --- | --- | --- |
| **Target** | `startours.hv` | `http://startours.hv/` |
| **Concurrency / Threads** | `100` | `50` |
| **Recursion** | Single-level (no auto-recursion) | Recursive (`depth: 4`) |
| **Redirect Handling** | Follows redirects automatically | Does not follow redirects (`redirects: false`) |
| **Link Extraction** | Not enabled | Enabled (`extract_links: true`) |
| **Extensions Flag** | Built-in / wordlist includes `.html` | None (`extensions: []`) |
| **Output Format** | Structured JSON (`path`, `status_code`, `length`, `title`) | Plain text (with verbose configuration header) |

---

## 2. Side-by-Side Discovery Results

| Path | Wired Recon | Feroxbuster | Analysis |
| --- | --- | --- | --- |
| `/` | Not listed | `200` (2471 B) | Feroxbuster includes the root path in its output. |
| `/index.php` | `200` (2469 B, title: `"Hello!"`) | `200` (2471 B) | Both discovered; Wired Recon also extracted the HTML `<title>`. |
| `/robots.txt` | `200` (40 B) | `200` (41 B) | Both discovered. |
| `/sitemap.xml` | `200` (243 B) | `200` (244 B) | Both discovered. |
| `/staradmin` | `200` (9 B) | `301` → `/staradmin/` (316 B) | Wired Recon followed the redirect and reported final `200`; Feroxbuster showed the `301` directory redirect clearly. |
| `/staradmin/index.html` | Not discovered | `200` (10 B) | **Feroxbuster advantage:** Discovered via automatic recursion inside `/staradmin/`. |
| `/welcome.html` | `200` (8 B) | Not discovered | **Wired Recon advantage:** Feroxbuster missed it because `-x html` was not specified and `welcome.html` is not in `common.txt`. |
| `/.hta`, `/.htaccess`, `/.htpasswd`, `/server-status` | `403` (276 B, `"403 Forbidden"`) | Not listed | **Wired Recon advantage:** Clearly reported all four Apache `403` paths (useful for server fingerprinting). |
| `/super-sitepanel` | Not discovered | `404` (274 B) | **Feroxbuster advantage:** Extracted from response links (`robots.txt` / `sitemap.xml` / HTML) via `extract_links: true`. |

---

## 3. Key Findings & Takeaways

### Strengths Observed in Wired Recon
1. **Clean, machine-readable JSON output:** Produces a concise 60-line JSON report with `path`, `status_code`, `length`, and HTML `<title>`, making post-processing and reporting much easier than Feroxbuster's 280+ line default text log.
2. **HTML `<title>` extraction:** Immediately gives context on what a `200` or `403` page actually contains without manually opening every URL.
3. **Strong baseline coverage:** Caught `/welcome.html` and all four Apache `403` endpoints (`/.hta`, `/.htaccess`, `/.htpasswd`, `/server-status`) cleanly with zero rate-limit issues at `concurrency: 100`.

### Strengths Observed in Feroxbuster (Improvement Roadmap for Wired Recon)
1. **Redirect transparency (`301` / `Location`):** Reporting `301 => /staradmin/` immediately signals that `/staradmin` is a directory worth scanning deeper. Adding a `redirect_url` field (or optional `--no-follow-redirects` flag) to Wired Recon would make directory detection much clearer.
2. **Recursive scanning:** Feroxbuster automatically entered `/staradmin/` and discovered `/staradmin/index.html`. Adding optional bounded recursion (`--depth`) to Wired Recon would close this gap.
3. **Passive link & metadata extraction:** Feroxbuster's `extract_links` surfaced `/super-sitepanel` even though it was not in `common.txt`. Parsing `robots.txt`, `sitemap.xml`, and HTML links inside Wired Recon would further improve discovery depth without extra brute-force noise.
