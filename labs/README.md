# Security Labs — Hands-On Practice Write-Ups

This directory documents hands-on vulnerability analysis and defensive lab exercises completed alongside **Wired Recon** during the internship.

## PortSwigger Web Security Academy

| Category | Lab Title | Technique / Key Concept | Write-Up |
|---|---|---|---|
| **SQL Injection** | Blind SQL injection with conditional responses | Boolean-based blind SQLi via `TrackingId` cookie & `Welcome back` oracle | [blind-sqli-conditional-responses.md](portswigger/blind-sqli-conditional-responses.md) |
| **SQL Injection** | Blind SQL injection with time delays | Time-based blind SQLi using PostgreSQL `pg_sleep()` | [blind-sqli-time-delays.md](portswigger/blind-sqli-time-delays.md) |
| **SQL Injection** | Blind SQL injection with time delays and information retrieval | Conditional time delays (`CASE WHEN ... THEN pg_sleep(10)`) for password extraction | [blind-sqli-time-delays-retrieval.md](portswigger/blind-sqli-time-delays-retrieval.md) |
| **Cross-Site Scripting** | DOM XSS Labs | DOM sources (`location.search`) & sinks (`document.write`, `innerHTML`, jQuery/Angular) | [dom-xss-labs.md](portswigger/dom-xss-labs.md) |

## Hackviser Exercises

See [`hackviser/README.md`](hackviser/README.md) for the full overview.

| Exercise | Focus | Write-Up |
|---|---|---|
| **File Hunter** | FTP service exposure and file access boundaries | [file-hunter.md](hackviser/file-hunter.md) |
| **Reddict** | Redis service exposure and data access controls | [reddict.md](hackviser/reddict.md) |
| **Secure Command** | SSH authentication and Linux privilege boundaries | [secure-command.md](hackviser/secure-command.md) |
| **Query Gate** | MySQL service exposure and database access controls | [query-gate.md](hackviser/query-gate.md) |
| **Mount** | NFS share exposure and export permissions | [mount.md](hackviser/mount.md) |
