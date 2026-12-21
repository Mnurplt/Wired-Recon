// Intentionally vulnerable educational DOM XSS fixture for Wired Recon SAST demo
const params = new URLSearchParams(window.location.search);
const query = params.get("q") || "";

// Vulnerable DOM HTML sink (elevated to CRITICAL due to URLSearchParams source)
document.getElementById("results").innerHTML = query;

// Safe sanitized sink (NOT flagged)
document.getElementById("safe-results").innerHTML = DOMPurify.sanitize(query);

// Vulnerable DOM URL redirection sink
const next = params.get("next");
if (next) {
  window.location.href = next;
}
