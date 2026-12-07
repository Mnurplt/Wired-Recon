# Security Labs — Hands-On Practice Write-Ups

This directory documents hands-on vulnerability analysis and exploitation labs completed alongside the **Wired Recon** engineering project during the internship.

## Solved Labs Index

| Category | Lab Title | Technique / Key Concept | Write-Up |
|---|---|---|---|
| **SQL Injection** | Blind SQL injection with conditional responses | Boolean-based blind SQLi via `TrackingId` cookie & `Welcome back` oracle | [blind-sqli-conditional-responses.md](portswigger/blind-sqli-conditional-responses.md) |
| **SQL Injection** | Blind SQL injection with time delays | Time-based blind SQLi using PostgreSQL `pg_sleep()` | [blind-sqli-time-delays.md](portswigger/blind-sqli-time-delays.md) |
| **SQL Injection** | Blind SQL injection with time delays and information retrieval | Conditional time delays (`CASE WHEN ... THEN pg_sleep(10)`) for password extraction | [blind-sqli-time-delays-retrieval.md](portswigger/blind-sqli-time-delays-retrieval.md) |
| **Cross-Site Scripting** | DOM XSS Labs (PortSwigger Web Security Academy) | DOM sources (`location.search`) & sinks (`document.write`, `innerHTML`, jQuery/Angular) | [dom-xss-labs.md](portswigger/dom-xss-labs.md) |
