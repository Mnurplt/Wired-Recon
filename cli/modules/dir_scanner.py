"""
Asynchronous directory / file discovery module.
Minimal but effective HTTP fuzzing with concurrency control, redirect transparency,
optional bounded recursion, passive link extraction, and soft-404 filtering.
"""
import asyncio
import difflib
import html
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Set, Tuple
from urllib.parse import urljoin, urlsplit

import aiohttp
from rich.markup import escape
from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TextColumn,
    TimeRemainingColumn,
)

from core.config import ReconConfig
from core.logger import create_table, console, log_info, log_success, log_warn, log_status

DEFAULT_STATUS_CODES: Set[int] = {200, 204, 301, 302, 307, 308, 401, 403, 405, 500}
REDIRECT_STATUS_CODES: Set[int] = {301, 302, 303, 307, 308}


@dataclass
class DirectoryResult:
    """Stores a single discovered HTTP path."""
    path: str
    status_code: int
    length: int
    title: str
    redirect_url: Optional[str] = None


def build_dir_candidates(words: List[str], extensions: List[str]) -> List[str]:
    """Build deduplicated directory/file candidates without exponential extension growth."""
    base_candidates: List[str] = []
    seen: Set[str] = set()
    for entry in words:
        cleaned = entry.strip().strip("/")
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        base_candidates.append(cleaned)

    candidates: List[str] = list(base_candidates)
    for raw_ext in extensions:
        ext = raw_ext.strip()
        if not ext:
            continue
        for word in base_candidates:
            segments = word.split("/")
            last_segment = segments[-1]
            if "." in last_segment or any(seg.startswith(".") for seg in segments):
                continue
            suffix = f"{word}{ext}"
            if suffix not in seen:
                seen.add(suffix)
                candidates.append(suffix)

    return candidates


def load_dir_wordlist(wordlist_path: Path) -> List[str]:
    """Load directory candidates from disk or fallback to a compact builtin list."""
    defaults = [
        "admin", "administrator", "login", "logout", "dashboard", "api", "api/v1", "api/v2",
        "config", "test", "backup", "backups", "dev", "development", "staging", "git", ".git",
        ".git/HEAD", ".env", ".env.example", ".gitignore", ".htaccess", "robots.txt",
        "sitemap.xml", "uploads", "upload", "files", "images", "assets", "static", "js", "css",
        "include", "includes", "app", "server-status", "swagger", "swagger-ui.html", "docs",
        "openapi.json", "graphql", "console", "phpinfo", "phpinfo.php", "info.php", "temp", "tmp",
        "database", "db", "dump.sql", "wp-admin", "wp-login.php", "wp-content", "secret", "private",
        "internal", "metrics", "health", "healthcheck", "actuator", "actuator/health", "actuator/env",
        "actuator/beans"
    ]

    if not wordlist_path.exists():
        return defaults

    with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as handle:
        words = (line.strip() for line in handle)
        cleaned = [word for word in words if word and not word.startswith("#")]
    return cleaned or defaults


def extract_paths_from_robots(text: str) -> List[str]:
    """Extract normalized relative paths from Disallow/Allow directives in robots.txt."""
    paths: List[str] = []
    seen: Set[str] = set()
    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.match(r"^(?:Disallow|Allow)\s*:\s*(\S+)", line, re.I)
        if not match:
            continue
        raw_path = match.group(1).strip()
        # Drop query/fragment and wildcard suffixes
        raw_path = raw_path.split("?", 1)[0].split("#", 1)[0]
        raw_path = raw_path.replace("*", "").replace("$", "").strip("/")
        if not raw_path or raw_path in seen:
            continue
        seen.add(raw_path)
        paths.append(raw_path)
    return paths


def extract_paths_from_sitemap(text: str, target_host: str) -> List[str]:
    """Extract normalized same-host paths from <loc> entries in sitemap.xml."""
    paths: List[str] = []
    seen: Set[str] = set()
    expected_host = target_host.lower()
    for raw_loc in re.findall(r"<loc[^>]*>(.*?)</loc>", text, re.I | re.S):
        loc = html.unescape(raw_loc).strip()
        if not loc:
            continue
        parsed = urlsplit(loc)
        if parsed.hostname and parsed.hostname.lower() != expected_host:
            continue
        cleaned = parsed.path.strip("/")
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        paths.append(cleaned)
    return paths


def extract_paths_from_html(body: str, base_url: str) -> List[str]:
    """Extract normalized same-host paths from href, src, and action attributes in HTML."""
    normalized_base = base_url.rstrip("/") + "/"
    base_host = (urlsplit(normalized_base).hostname or "").lower()
    paths: List[str] = []
    seen: Set[str] = set()

    for raw_ref in re.findall(r"""(?:href|src|action)\s*=\s*["']([^"']+)["']""", body, re.I):
        ref = html.unescape(raw_ref).strip()
        if not ref or ref.startswith(("#", "javascript:", "mailto:", "tel:", "data:")):
            continue
        resolved = urljoin(normalized_base, ref)
        parsed = urlsplit(resolved)
        if parsed.scheme not in {"http", "https"}:
            continue
        if parsed.hostname and base_host and parsed.hostname.lower() != base_host:
            continue
        cleaned = parsed.path.strip("/")
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        paths.append(cleaned)
    return paths


def _extract_recursible_dir(result: DirectoryResult, base_url: str) -> Optional[str]:
    """Return a normalized directory prefix if a result represents a browsable/redirected directory."""
    base_host = (urlsplit(base_url).hostname or "").lower()

    if result.status_code in REDIRECT_STATUS_CODES and result.redirect_url:
        resolved = urljoin(base_url.rstrip("/") + "/", result.redirect_url)
        parsed = urlsplit(resolved)
        if parsed.hostname and base_host and parsed.hostname.lower() != base_host:
            return None
        if parsed.path.endswith("/"):
            prefix = parsed.path.strip("/")
            return prefix or None

    cleaned = result.path.strip("/")
    if not cleaned:
        return None
    last_segment = cleaned.split("/")[-1]
    if result.status_code in {200, 403} and "." not in last_segment and not last_segment.startswith("."):
        return cleaned
    return None


async def fetch_soft404_baseline(
    session: aiohttp.ClientSession,
    base_url: str,
    timeout: float,
    user_agent: str,
    status_codes: Optional[Set[int]] = None,
    follow_redirects: bool = False,
) -> Optional[Tuple[int, str]]:
    """Request a random non-existent path to capture a soft-404 baseline response."""
    normalized_base = base_url.rstrip("/")
    if "://" not in normalized_base:
        normalized_base = f"http://{normalized_base}"

    allowed_codes = DEFAULT_STATUS_CODES if status_codes is None else status_codes
    url = f"{normalized_base}/wired-recon-404-{uuid.uuid4().hex[:12]}"

    try:
        async with session.get(
            url,
            headers={"User-Agent": user_agent, "Accept": "text/html,application/json,*/*"},
            timeout=aiohttp.ClientTimeout(total=timeout),
            allow_redirects=follow_redirects,
        ) as response:
            text = await response.text(errors="ignore")
            body = text.strip()
            if response.status != 404 and response.status in allowed_codes:
                return (response.status, body)
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        return None

    return None


async def _fetch_passive_seed_paths(
    session: aiohttp.ClientSession,
    base_url: str,
    timeout: float,
    user_agent: str,
) -> List[str]:
    """Passively fetch robots.txt and sitemap.xml and extract candidate paths."""
    normalized_base = base_url.rstrip("/")
    if "://" not in normalized_base:
        normalized_base = f"http://{normalized_base}"
    target_host = urlsplit(normalized_base).hostname or ""

    discovered: List[str] = []
    seen: Set[str] = set()

    for seed_name, extractor in (
        ("robots.txt", lambda txt: extract_paths_from_robots(txt)),
        ("sitemap.xml", lambda txt: extract_paths_from_sitemap(txt, target_host)),
    ):
        url = f"{normalized_base}/{seed_name}"
        try:
            async with session.get(
                url,
                headers={"User-Agent": user_agent, "Accept": "text/plain,application/xml,*/*"},
                timeout=aiohttp.ClientTimeout(total=timeout),
                allow_redirects=True,
            ) as response:
                if response.status != 200:
                    continue
                body = await response.text(errors="ignore")
                for path in extractor(body):
                    if path not in seen:
                        seen.add(path)
                        discovered.append(path)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            continue

    return discovered


async def probe_directory(
    session: aiohttp.ClientSession,
    base_url: str,
    candidate: str,
    timeout: float,
    user_agent: str,
    extensions: List[str],
    status_codes: Optional[Set[int]] = None,
    soft404_baseline: Optional[Tuple[int, str]] = None,
    request_delay: float = 0.0,
    max_retries: int = 1,
    follow_redirects: bool = False,
    extracted_links_out: Optional[Set[str]] = None,
) -> Optional[DirectoryResult]:
    """Probe a single path and return it when it appears valid."""
    cleaned = candidate.strip("/")
    if not cleaned:
        return None

    normalized_base = base_url.rstrip("/")
    if "://" not in normalized_base:
        normalized_base = f"http://{normalized_base}"

    allowed_codes = DEFAULT_STATUS_CODES if status_codes is None else status_codes

    urls = [f"{normalized_base}/{cleaned}"]
    for ext in extensions:
        if not ext:
            continue
        urls.append(f"{normalized_base}/{cleaned}{ext}")

    prefix = f"{normalized_base}/"
    attempts = max(0, max_retries) + 1

    for url in urls:
        for attempt in range(attempts):
            if request_delay > 0:
                await asyncio.sleep(request_delay)
            try:
                async with session.get(
                    url,
                    headers={"User-Agent": user_agent, "Accept": "text/html,application/json,*/*"},
                    timeout=aiohttp.ClientTimeout(total=timeout),
                    allow_redirects=follow_redirects,
                ) as response:
                    text = await response.text(errors="ignore")
                    body = text.strip()
                    if response.status not in allowed_codes:
                        break

                    if soft404_baseline is not None:
                        baseline_status, baseline_body = soft404_baseline
                        if response.status == baseline_status:
                            similarity = difflib.SequenceMatcher(
                                None, baseline_body.lower(), body.lower()
                            ).ratio()
                            if similarity >= 0.90:
                                break

                    if response.status == 200:
                        lower = body.lower()
                        if not body:
                            break
                        if "404 not found" in lower or "page not found" in lower:
                            break
                        if "apache" in lower and "not found" in lower and len(body) < 200:
                            break
                        if extracted_links_out is not None:
                            for found_link in extract_paths_from_html(body, normalized_base):
                                extracted_links_out.add(found_link)

                    headers = getattr(response, "headers", None) or {}
                    redirect_url: Optional[str] = None
                    if response.status in REDIRECT_STATUS_CODES:
                        location = headers.get("Location") or headers.get("location")
                        if location:
                            redirect_url = str(location).strip()
                    elif follow_redirects and getattr(response, "history", None):
                        final_url = str(getattr(response, "url", "") or "").strip()
                        if final_url and final_url != url:
                            redirect_url = final_url

                    title_match = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
                    title = html.unescape(title_match.group(1)).strip() if title_match else "-"
                    path = f"/{url[len(prefix):]}" if url.startswith(prefix) else f"/{cleaned}"
                    return DirectoryResult(
                        path=path,
                        status_code=response.status,
                        length=len(body.encode("utf-8", errors="ignore")),
                        title=title[:80],
                        redirect_url=redirect_url,
                    )
            except (aiohttp.ClientError, asyncio.TimeoutError):
                if attempt + 1 < attempts:
                    continue
                break
            except ValueError:
                break

    return None


async def run_dir_scan(config: ReconConfig) -> List[DirectoryResult]:
    """Run a directory fuzzing pass with optional recursion and passive link extraction."""
    log_status("Directory Fuzzing (L7 - HTTP)")
    log_info(f"Target: [bold #d6dbe2]{escape(config.target)}[/bold #d6dbe2]")

    words = load_dir_wordlist(config.dir_wordlist)
    if not words:
        words = ["admin", "login", "api", "docs", "static"]

    base_candidates = build_dir_candidates(words, config.extensions)
    base_url = (
        config.get_http_base_url()
        if hasattr(config, "get_http_base_url")
        else f"http://{config.target}"
    )
    allowed_status_codes = set(config.status_codes_to_show)
    insecure = getattr(config, "insecure", False)
    request_delay = getattr(config, "request_delay", 0.0)
    max_retries = getattr(config, "max_retries", 1)
    follow_redirects = getattr(config, "follow_redirects", False)
    recursive = getattr(config, "recursive", False)
    max_depth = max(0, getattr(config, "max_depth", 2))
    extract_links = getattr(config, "extract_links", False)

    semaphore = asyncio.Semaphore(config.concurrency_limit)
    results: List[DirectoryResult] = []
    seen_candidates: Set[str] = set()
    scanned_dirs: Set[str] = set()
    connector = aiohttp.TCPConnector(
        limit=config.concurrency_limit,
        ssl=False if insecure else None,
    )

    async with aiohttp.ClientSession(connector=connector) as session:
        soft404_baseline = await fetch_soft404_baseline(
            session=session,
            base_url=base_url,
            timeout=config.timeout,
            user_agent=config.user_agent,
            status_codes=allowed_status_codes,
            follow_redirects=follow_redirects,
        )
        if soft404_baseline is not None:
            log_warn(
                f"Soft-404 baseline detected (HTTP {soft404_baseline[0]}). "
                "Filtering responses with >= 90% similarity."
            )

        initial_candidates: List[str] = list(base_candidates)
        if extract_links:
            seed_paths = await _fetch_passive_seed_paths(
                session=session,
                base_url=base_url,
                timeout=config.timeout,
                user_agent=config.user_agent,
            )
            added = 0
            existing = set(initial_candidates)
            for seed in seed_paths:
                if seed not in existing:
                    existing.add(seed)
                    initial_candidates.append(seed)
                    added += 1
            if added:
                log_info(
                    f"Passive extraction added [bold #75c1c9]{added}[/bold #75c1c9] "
                    "candidate paths from robots.txt / sitemap.xml."
                )

        async def scan_batch(
            batch: List[str],
            description: str,
            links_collector: Optional[Set[str]],
        ) -> List[DirectoryResult]:
            deduped = [c for c in batch if c not in seen_candidates]
            if not deduped:
                return []
            seen_candidates.update(deduped)
            batch_results: List[DirectoryResult] = []

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(complete_style="#75c1c9", finished_style="#83bd93"),
                TextColumn("[#8ab6d3]{task.percentage:>3.0f}%"),
                TimeRemainingColumn(),
                console=console,
            ) as progress:
                task = progress.add_task(description, total=len(deduped))

                async def worker(candidate: str):
                    async with semaphore:
                        try:
                            result = await probe_directory(
                                session=session,
                                base_url=base_url,
                                candidate=candidate,
                                timeout=config.timeout,
                                user_agent=config.user_agent,
                                extensions=[],
                                status_codes=allowed_status_codes,
                                soft404_baseline=soft404_baseline,
                                request_delay=request_delay,
                                max_retries=max_retries,
                                follow_redirects=follow_redirects,
                                extracted_links_out=links_collector,
                            )
                        finally:
                            progress.advance(task)
                        if result:
                            batch_results.append(result)
                            results.append(result)
                            redirect_suffix = (
                                f" [#d9bb6f]=> {escape(result.redirect_url)}[/#d9bb6f]"
                                if result.redirect_url
                                else ""
                            )
                            log_success(
                                f"Discovered: [bold #83bd93]{escape(result.path)}[/bold #83bd93] "
                                f"[#87939f]HTTP {result.status_code}[/#87939f]{redirect_suffix}"
                            )

                await asyncio.gather(*(worker(c) for c in deduped))

            return batch_results

        extracted_html_links: Optional[Set[str]] = set() if extract_links else None
        frontier_results = await scan_batch(
            initial_candidates,
            "[#75c1c9]Scanning HTTP paths...",
            extracted_html_links,
        )

        # Probe any newly extracted HTML links that were not in the initial wordlist
        if extract_links and extracted_html_links:
            extra_links = sorted(extracted_html_links - seen_candidates)
            if extra_links:
                log_info(
                    f"Probing [bold #75c1c9]{len(extra_links)}[/bold #75c1c9] "
                    "paths extracted from HTML responses..."
                )
                extra_results = await scan_batch(
                    extra_links,
                    "[#75c1c9]Scanning extracted links...",
                    None,
                )
                frontier_results.extend(extra_results)

        # Optional bounded recursive scanning
        if recursive and max_depth > 0:
            current_depth = 0
            while frontier_results and current_depth < max_depth:
                current_depth += 1
                next_dirs: List[str] = []
                for item in frontier_results:
                    dir_prefix = _extract_recursible_dir(item, base_url)
                    if dir_prefix and dir_prefix not in scanned_dirs:
                        scanned_dirs.add(dir_prefix)
                        next_dirs.append(dir_prefix)

                if not next_dirs:
                    break

                next_batch: List[str] = []
                for dir_prefix in next_dirs:
                    log_info(
                        f"Recursing (depth {current_depth}/{max_depth}) into "
                        f"[bold #75c1c9]/{escape(dir_prefix)}/[/bold #75c1c9]"
                    )
                    for cand in base_candidates:
                        next_batch.append(f"{dir_prefix}/{cand}")

                rec_links: Optional[Set[str]] = set() if extract_links else None
                frontier_results = await scan_batch(
                    next_batch,
                    f"[#75c1c9]Recursive scan (depth {current_depth}/{max_depth})...",
                    rec_links,
                )
                if extract_links and rec_links:
                    new_rec_links = sorted(rec_links - seen_candidates)
                    if new_rec_links:
                        frontier_results.extend(
                            await scan_batch(
                                new_rec_links,
                                f"[#75c1c9]Scanning extracted links (depth {current_depth})...",
                                None,
                            )
                        )

    results.sort(key=lambda item: (item.status_code, item.path))

    table = create_table(
        title=f"HTTP Paths Discovered for {escape(config.target)}",
        columns=["PATH", "STATUS", "SIZE", "TITLE", "REDIRECT"],
    )
    for item in results:
        table.add_row(
            f"[bold #83bd93]{escape(item.path)}[/bold #83bd93]",
            f"[#75c1c9]{item.status_code}[/#75c1c9]",
            f"{item.length} bytes",
            f"[#87939f]{escape(item.title)}[/#87939f]",
            f"[#d9bb6f]{escape(item.redirect_url)}[/#d9bb6f]" if item.redirect_url else "-",
        )

    console.print()
    console.print(table)
    log_info(f"Directory scan complete: [bold #83bd93]{len(results)}[/bold #83bd93] candidate paths discovered.\n")
    return results
