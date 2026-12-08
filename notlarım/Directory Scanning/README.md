# Directory Scanning — Study Notes

Structured English study notes (B1–B2 level) based on the **CyberVatan / Hackviser Directory Scanning** module.

## Contents

| # | Topic | Summary | File |
| :---: | --- | --- | --- |
| **1** | **Fundamentals & Core Tools** | Directory scanning, content discovery, fuzzing, SecLists wordlists, rate limiting, and tool overview (Gobuster, ffuf, Dirb, Feroxbuster) | [01-introduction-and-tools.md](01-introduction-and-tools.md) |
| **2** | **Manual Discovery** | Low-noise reconnaissance using `robots.txt`, `sitemap.xml`, and quick manual checks | [02-manual-discovery.md](02-manual-discovery.md) |
| **3** | **Gobuster (`dir` Mode)** | Key flags, basic directory scan, interpreting status codes, and file extension scanning | [03-gobuster.md](03-gobuster.md) |
| **4** | **Feroxbuster** | Recursive discovery, link extraction, response filtering, rate control, and Burp replay integration | [04-feroxbuster.md](04-feroxbuster.md) |
| **5** | **Dirb** | Built-in wordlist, default recursion, listable directory warnings, hotkeys, and `-X` extension scanning | [05-dirb.md](05-dirb.md) |
| **6** | **ffuf (Fuzz Faster U Fool)** | `FUZZ` keyword, matchers/filters (`-mc`, `-fs`, `-ac`), directory/extension discovery, and parameter value fuzzing | [06-ffuf.md](06-ffuf.md) |
| **7** | **Feroxbuster Command Reference** | Categorized cheat sheet of 46 Feroxbuster commands: filtering, auth/API, proxies, rate limits, smart modes, and pipelines | [07-feroxbuster-command-reference.md](07-feroxbuster-command-reference.md) |
| **8** | **ffuf Command Reference** | Verified cheat sheet of ffuf commands: HTTP methods/headers, multi-wordlists, matchers/filters, recursion, and output | [08-ffuf-command-reference.md](08-ffuf-command-reference.md) |
| **9** | **Wired Recon vs. Feroxbuster Benchmark** | Side-by-side comparison on Hackviser `startours.hv` lab VM, coverage analysis, and Wired Recon improvement roadmap | [09-wired-recon-vs-feroxbuster-benchmark.md](09-wired-recon-vs-feroxbuster-benchmark.md) |
