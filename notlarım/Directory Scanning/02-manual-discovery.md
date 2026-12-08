# 2. Manual Discovery (`robots.txt` & `sitemap.xml`)

> **One-sentence summary:** Before running automated scanners, manually checking standard public files like `robots.txt` and `sitemap.xml` often reveals hidden paths, admin panels, and site structure with minimal noise.

> [!NOTE]
> **What you will learn in this note:**
> - Why manual discovery should come before noisy automated brute-forcing,
> - How `robots.txt` works and why `Disallow` entries are valuable clues for pentesters,
> - How `sitemap.xml` helps map out important, neglected, or hard-to-find pages,
> - A few quick extra manual checks that complement these two files.

**Source:** CyberVatan / Hackviser — Directory Scanning Module

---

## 1. `robots.txt`

`robots.txt` is a standard plain-text file placed at the root of a website (`https://target.com/robots.txt`) that tells search engine crawlers (bots) which paths they may or may not crawl.

- Website owners use the `Disallow` directive to tell crawlers not to visit certain directories or pages.
- **Important limitation:** `Disallow` only asks polite crawlers not to crawl a path—it does **not** enforce access control, and the page may still appear in search results if linked elsewhere.
- Because `robots.txt` is publicly readable, listing sensitive paths inside it does not hide them; instead, it directly highlights paths that deserve closer inspection.

### Example

Request URL:
```text
https://target.com/robots.txt
```

Sample content:
```text
User-agent: *
Disallow: /admin
Disallow: /private_data
Disallow: /temp
```

For a penetration tester, an entry like `Disallow: /admin` immediately signals a potential administrative interface or sensitive area that should be investigated further.

---

## 2. `sitemap.xml`

`sitemap.xml` is an XML file (`https://target.com/sitemap.xml`) that provides a structured map of the important URLs a website owner wants search engines to discover and index. It can also include optional metadata such as last modification dates (`<lastmod>`), update frequency (`<changefreq>`), and priority (`<priority>`).

- It does **not** have to include every page on the site, but on large or frequently updated websites it often exposes older, forgotten, or deeply nested pages.
- During a security assessment, `sitemap.xml` gives you a quick overview of the application's surface area and can reveal endpoints that are not visible in the main navigation menu.

### Example

Request URL:
```text
https://target.com/sitemap.xml
```

Sample content:
```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
   <url>
      <loc>http://www.example.com/</loc>
      <lastmod>2024-01-01</lastmod>
      <changefreq>daily</changefreq>
      <priority>1.0</priority>
   </url>
   <url>
      <loc>http://www.example.com/about</loc>
   </url>
   <url>
      <loc>http://www.example.com/contact</loc>
   </url>
</urlset>
```

---

## 3. Additional Quick Manual Checks

> [!TIP]
> Alongside `robots.txt` and `sitemap.xml`, pentesters commonly check a few other low-noise sources before launching automated scans:
> - **Page source & JavaScript files:** Look for commented-out paths, hardcoded API endpoints (e.g., `/api/v1/...`), or staging URLs.
> - **`/.well-known/security.txt`:** Standard security contact and policy file; sometimes lists scope or related domains.
> - **HTTP response headers & error pages:** Custom `404` or `403` pages often reveal the web server or framework in use, which helps you pick better wordlists and file extensions later.
