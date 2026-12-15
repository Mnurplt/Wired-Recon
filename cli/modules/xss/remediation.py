"""
Deterministic, OWASP-aligned XSS Remediation Knowledge Base.

Maps each detected ContextType (and optional language/framework) to exact root-cause
explanations, context-appropriate encoding/sanitization rules, CSP guidance, and
vulnerable-vs-secure code examples.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .models import CodeExample, ContextType, RemediationAdvice

OWASP_XSS_CHEAT_SHEET = (
    "https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html"
)
OWASP_DOM_XSS_CHEAT_SHEET = (
    "https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html"
)

# Context-specific dangerous characters used by DAST filter probing to determine exploitability
CRITICAL_CHARS_BY_CONTEXT: Dict[ContextType, List[str]] = {
    ContextType.HTML_TEXT: ["<", ">"],
    ContextType.HTML_ATTR_DOUBLE: ['"'],
    ContextType.HTML_ATTR_SINGLE: ["'"],
    ContextType.HTML_ATTR_UNQUOTED: [" ", ">", "/", '"', "'"],
    ContextType.HTML_ATTR_URL: [":", '"', "'", "<", ">"],
    ContextType.HTML_ATTR_EVENT: ['"', "'", "(", ")", ";", "\\", "<"],
    ContextType.HTML_COMMENT: [">", "-"],
    ContextType.HTML_TAG_OR_ATTR_NAME: [" ", ">", "/", "="],
    ContextType.JS_STRING_DOUBLE: ['"', "\\", "<", "/"],
    ContextType.JS_STRING_SINGLE: ["'", "\\", "<", "/"],
    ContextType.JS_TEMPLATE_LITERAL: ["`", "$", "{", "\\", "<", "/"],
    ContextType.JS_CODE: ["(", ")", ";", "<", "/", '"', "'"],
    ContextType.JS_COMMENT: ["\n", "<", "/"],
    ContextType.CSS_STYLE: ["<", "/", "(", ")", ";", '"', "'"],
    ContextType.DOM_HTML_SINK: ["<", ">", '"', "'"],
    ContextType.DOM_EXEC_SINK: ["(", ")", ";", '"', "'"],
    ContextType.DOM_URL_SINK: [":", "<", ">"],
    ContextType.UNKNOWN: ["<", ">", '"', "'"],
}


def get_critical_chars_for_context(context: ContextType) -> List[str]:
    """Return characters that enable breakout or payload execution in the given context."""
    return list(CRITICAL_CHARS_BY_CONTEXT.get(context, ["<", ">", '"', "'"]))


_REMEDIATION_DB: Dict[ContextType, RemediationAdvice] = {
    ContextType.HTML_TEXT: RemediationAdvice(
        context=ContextType.HTML_TEXT,
        title="HTML Body / Element Text Context",
        summary="HTML-entity encode untrusted input before rendering inside HTML element text.",
        why_vulnerable=(
            "Unencoded '<' and '>' characters allow an attacker to inject arbitrary HTML elements "
            "such as <script>, <img onerror=...>, or <svg onload=...> directly into the DOM."
        ),
        encoding_rule=(
            "Encode & -> &amp;, < -> &lt;, > -> &gt;, \" -> &quot;, ' -> &#x27;. "
            "If rich HTML formatting is strictly required, sanitize with an allowlist HTML sanitizer "
            "(e.g., DOMPurify on the client or nh3/bleach on the server)."
        ),
        csp_recommendation=(
            "Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>'; object-src 'none';"
        ),
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-html-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<div>{{ user_input | safe }}</div>",
                secure="<div>{{ user_input }}</div>  {# Jinja2 autoescaping is enabled by default for .html #}",
                notes="Never apply '| safe' or Markup() to untrusted user input.",
            ),
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable="<div><?= $_GET['q'] ?></div>",
                secure="<div><?= htmlspecialchars($_GET['q'], ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></div>",
                notes="Always pass ENT_QUOTES and explicit UTF-8 encoding.",
            ),
            CodeExample(
                language="javascript",
                framework="DOM / Vanilla JS",
                vulnerable="element.innerHTML = userInput;",
                secure="element.textContent = userInput;",
                notes="textContent inserts raw text without invoking the HTML parser.",
            ),
            CodeExample(
                language="javascript",
                framework="React",
                vulnerable="<div dangerouslySetInnerHTML={{ __html: userInput }} />",
                secure="<div>{userInput}</div>",
                notes="React escapes JSX text nodes automatically; if HTML is required, wrap with DOMPurify.sanitize().",
            ),
        ],
    ),
    ContextType.HTML_ATTR_DOUBLE: RemediationAdvice(
        context=ContextType.HTML_ATTR_DOUBLE,
        title="Double-Quoted HTML Attribute Context",
        summary="HTML-attribute encode untrusted data (especially '\"' and '&') inside double-quoted attributes.",
        why_vulnerable=(
            "An unencoded double quote (\") terminates the attribute value early, allowing the attacker "
            "to inject new attributes such as onmouseover=... or autofocus onfocus=..., or close the tag."
        ),
        encoding_rule=(
            "Keep attribute values wrapped in double quotes and encode '\"' -> &quot;, '&' -> &amp;, "
            "'<' -> &lt;, '>' -> &gt;."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-html-attribute-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable='<input name="q" value="{{ query | safe }}">',
                secure='<input name="q" value="{{ query }}">',
                notes="With autoescape enabled, Jinja2 encodes quotes into &#34; / &quot;.",
            ),
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable='<input name="q" value="<?= $_GET[\'q\'] ?>">',
                secure='<input name="q" value="<?= htmlspecialchars($_GET[\'q\'], ENT_QUOTES, \'UTF-8\') ?>">',
            ),
            CodeExample(
                language="javascript",
                framework="DOM / Vanilla JS",
                vulnerable='container.innerHTML = `<input value="${userInput}">`;',
                secure='const input = document.createElement("input");\ninput.setAttribute("value", userInput);',
                notes="DOM APIs like setAttribute() do not parse HTML markup.",
            ),
        ],
    ),
    ContextType.HTML_ATTR_SINGLE: RemediationAdvice(
        context=ContextType.HTML_ATTR_SINGLE,
        title="Single-Quoted HTML Attribute Context",
        summary="Encode single quotes (&#x27;) or switch to double-quoted attributes with full HTML attribute encoding.",
        why_vulnerable=(
            "An unencoded single quote (') breaks out of the attribute value. Many legacy encoders "
            "(such as PHP htmlspecialchars without ENT_QUOTES) do not encode single quotes by default."
        ),
        encoding_rule=(
            "Encode ' -> &#x27; (or &#39;), \" -> &quot;, & -> &amp;, < -> &lt;, > -> &gt;. "
            "Prefer double-quoted attributes consistently across templates."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-html-attribute-contexts",
        examples=[
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable="<input value='<?= htmlspecialchars($val, ENT_COMPAT, \"UTF-8\") ?>'>",
                secure='<input value="<?= htmlspecialchars($val, ENT_QUOTES, \'UTF-8\') ?>">',
                notes="ENT_COMPAT leaves single quotes unescaped; always use ENT_QUOTES.",
            ),
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<input value='{{ val | safe }}'>",
                secure='<input value="{{ val }}">',
            ),
        ],
    ),
    ContextType.HTML_ATTR_UNQUOTED: RemediationAdvice(
        context=ContextType.HTML_ATTR_UNQUOTED,
        title="Unquoted HTML Attribute Context",
        summary="Always wrap HTML attribute values in quotes and apply HTML attribute encoding.",
        why_vulnerable=(
            "Standard HTML entity encoding does NOT protect unquoted attributes! A simple space, tab, "
            "newline, or '/' character terminates the attribute and lets an attacker inject an event handler "
            "(e.g., 'x autofocus onfocus=alert(1)')."
        ),
        encoding_rule=(
            "1. Always quote the attribute value (value=\"...\"). "
            "2. Apply standard HTML attribute encoding (&, <, >, \", ')."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-html-attribute-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<input type=text value={{ user_input }}>",
                secure='<input type="text" value="{{ user_input }}">',
                notes="Quoting the attribute is mandatory even when autoescape is active.",
            ),
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable="<input value=<?= htmlspecialchars($val, ENT_QUOTES, 'UTF-8') ?>>",
                secure='<input value="<?= htmlspecialchars($val, ENT_QUOTES, \'UTF-8\') ?>">',
            ),
        ],
    ),
    ContextType.HTML_ATTR_URL: RemediationAdvice(
        context=ContextType.HTML_ATTR_URL,
        title="URL Attribute Context (href / src / action)",
        summary="Validate the URL scheme against a strict allowlist (http, https, relative) before HTML-encoding.",
        why_vulnerable=(
            "HTML entity encoding alone does NOT block 'javascript:alert(1)' or 'data:text/html,...' "
            "URIs in href, src, action, or formaction attributes because they contain no HTML metacharacters."
        ),
        encoding_rule=(
            "1. Parse the URL and enforce an explicit scheme allowlist: ('http', 'https', or relative '/' path). "
            "2. Reject 'javascript:', 'vbscript:', and 'data:' schemes (ignoring leading whitespace/control chars). "
            "3. HTML-attribute encode the validated URL."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-url-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Python / Flask",
                vulnerable='<a href="{{ next_url }}">Continue</a>',
                secure=(
                    "from urllib.parse import urlparse\n"
                    "parsed = urlparse(next_url.strip())\n"
                    "safe_url = next_url if parsed.scheme in ('', 'http', 'https') else '/'\n"
                    '# Template: <a href="{{ safe_url }}">Continue</a>'
                ),
                notes="Also guard against protocol-relative '//evil.com' if open redirects are a concern.",
            ),
            CodeExample(
                language="javascript",
                framework="React / JS",
                vulnerable="<a href={userUrl}>Profile</a>",
                secure=(
                    "function safeHref(raw) {\n"
                    "  const url = new URL(raw, window.location.origin);\n"
                    "  return ['http:', 'https:'].includes(url.protocol) ? url.href : '#';\n"
                    "}\n"
                    "// JSX: <a href={safeHref(userUrl)}>Profile</a>"
                ),
            ),
        ],
    ),
    ContextType.HTML_ATTR_EVENT: RemediationAdvice(
        context=ContextType.HTML_ATTR_EVENT,
        title="Inline Event Handler Attribute Context (onclick / onerror / onload)",
        summary="Eliminate inline event handlers; pass data via HTML data-* attributes and bind listeners in JS.",
        why_vulnerable=(
            "Event handler attributes (onclick=\"...\") are parsed TWICE: first by the HTML parser "
            "(which decodes HTML entities like &#x27; back into literal quotes!), and then by the JS engine. "
            "Because of this nested HTML+JS parsing, standard HTML encoding is completely bypassed."
        ),
        encoding_rule=(
            "Do NOT interpolate untrusted input into inline event handlers. Move the value into a "
            "quoted HTML data-* attribute (HTML-encoded) and read it via element.dataset in an external "
            "addEventListener() handler."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'self'; (blocks all inline handlers)",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-javascript-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Vanilla JS",
                vulnerable='<button onclick="openUser(\'{{ username }}\')">Open</button>',
                secure=(
                    '<button class="js-open-user" data-username="{{ username }}">Open</button>\n'
                    "<script>\n"
                    "document.querySelectorAll('.js-open-user').forEach(btn => {\n"
                    "  btn.addEventListener('click', () => openUser(btn.dataset.username));\n"
                    "});\n"
                    "</script>"
                ),
                notes="Separating data from code completely eliminates nested HTML+JS escaping bugs.",
            ),
            CodeExample(
                language="php",
                framework="PHP / Vanilla JS",
                vulnerable='<a onclick="track(\'<?= htmlspecialchars($id, ENT_QUOTES) ?>\')">Click</a>',
                secure='<a class="js-track" data-id="<?= htmlspecialchars($id, ENT_QUOTES, \'UTF-8\') ?>">Click</a>',
            ),
        ],
    ),
    ContextType.HTML_COMMENT: RemediationAdvice(
        context=ContextType.HTML_COMMENT,
        title="HTML Comment Context",
        summary="Avoid placing untrusted input inside HTML comments, or strip/encode '--' and '>'.",
        why_vulnerable=(
            "Injecting '-->' closes the HTML comment prematurely, placing subsequent attacker input "
            "directly into HTML body context (e.g., '--><script>alert(1)</script><!--')."
        ),
        encoding_rule=(
            "Never echo untrusted input inside HTML comments. If unavoidable, HTML-encode '<', '>', "
            "and replace '--' sequences so the comment cannot be closed."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=OWASP_XSS_CHEAT_SHEET,
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<!-- debug user: {{ user_input | safe }} -->",
                secure="{# Server-side template comment; never emitted to HTML #}",
                notes="Use server-side template comments instead of HTML comments for debug info.",
            ),
        ],
    ),
    ContextType.HTML_TAG_OR_ATTR_NAME: RemediationAdvice(
        context=ContextType.HTML_TAG_OR_ATTR_NAME,
        title="Dynamic HTML Tag Name or Attribute Name Context",
        summary="Never construct HTML tag or attribute names from untrusted input; use a strict allowlist.",
        why_vulnerable=(
            "Encoding cannot safely neutralize untrusted tag or attribute names. An attacker can "
            "inject arbitrary executable tags (<script>, <svg>) or event attributes (onload, onclick)."
        ),
        encoding_rule=(
            "Map user selection to a fixed, hardcoded allowlist of safe tag/attribute names "
            "(e.g., {'bold': 'strong', 'italic': 'em'}) and reject all other values."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=OWASP_XSS_CHEAT_SHEET,
        examples=[
            CodeExample(
                language="python",
                framework="Python / Jinja2",
                vulnerable="<{{ tag_name }}>Hello</{{ tag_name }}>",
                secure=(
                    "ALLOWED_TAGS = {'p', 'span', 'strong', 'em'}\n"
                    "safe_tag = tag_name if tag_name in ALLOWED_TAGS else 'span'"
                ),
            ),
        ],
    ),
    ContextType.JS_STRING_DOUBLE: RemediationAdvice(
        context=ContextType.JS_STRING_DOUBLE,
        title="JavaScript Double-Quoted String Context",
        summary="Pass server data to JS via JSON-serialized data attributes or <script type='application/json'>, or hex-escape JS strings.",
        why_vulnerable=(
            "HTML entity encoding is NOT decoded inside <script> blocks, and unescaped '\"', '\\', "
            "newlines, or '</script>' sequences allow immediate breakout into arbitrary JavaScript execution."
        ),
        encoding_rule=(
            "Best practice: Avoid interpolating directly into <script> blocks. Emit JSON inside a "
            '<script type="application/json" id="app-data"> element (escaping \'<\' as \'\\u003c\') and '
            "parse with JSON.parse(), or use Jinja2's `| tojson` filter."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-javascript-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable='<script>const user = "{{ username }}";</script>',
                secure=(
                    '<script id="user-data" type="application/json">{{ username | tojson }}</script>\n'
                    '<script>const user = JSON.parse(document.getElementById("user-data").textContent);</script>'
                ),
                notes="Flask/Jinja2's `| tojson` escapes <, >, &, and ' to \\u003c, \\u003e, \\u0026, \\u0027.",
            ),
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable='<script>const user = "<?= $_GET[\'u\'] ?>";</script>',
                secure=(
                    "<script>const user = <?= json_encode($_GET['u'], "
                    "JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?>;</script>"
                ),
                notes="Note: json_encode already emits surrounding quotes; do not wrap it in extra quotes.",
            ),
        ],
    ),
    ContextType.JS_STRING_SINGLE: RemediationAdvice(
        context=ContextType.JS_STRING_SINGLE,
        title="JavaScript Single-Quoted String Context",
        summary="Use safe JSON serialization (escaping <, >, ', \") or data-* attributes instead of single-quoted JS interpolation.",
        why_vulnerable=(
            "Unescaped single quotes ('), backslashes (\\), line terminators, or '</script>' allow "
            "breaking out of the JS string literal and executing arbitrary JavaScript."
        ),
        encoding_rule=(
            'Prefer passing data via JSON in a non-executable <script type="application/json"> block '
            "or HTML data-* attributes. If serializing inline, use a JSON serializer that escapes "
            "'<', '>', '&', '\"', and \"'\" as \\uXXXX sequences."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-javascript-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<script>const query = '{{ q }}';</script>",
                secure="<script>const query = {{ q | tojson }};</script>",
                notes="Remove the surrounding single quotes when using `| tojson`.",
            ),
            CodeExample(
                language="php",
                framework="PHP",
                vulnerable="<script>const query = '<?= htmlspecialchars($q) ?>';</script>",
                secure=(
                    "<script>const query = <?= json_encode($q, "
                    "JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?>;</script>"
                ),
            ),
        ],
    ),
    ContextType.JS_TEMPLATE_LITERAL: RemediationAdvice(
        context=ContextType.JS_TEMPLATE_LITERAL,
        title="JavaScript Template Literal (`...`) Context",
        summary="Never interpolate untrusted data inside JS backtick template literals; use JSON serialization or DOM APIs.",
        why_vulnerable=(
            "Inside ES6 template literals (`...`), attackers can break out using a backtick (`), "
            "inject arbitrary expressions via '${...}' without even closing the literal, or close the "
            "script block with '</script>'."
        ),
        encoding_rule=(
            "Do not place untrusted server variables inside JS template literals. Serialize data as "
            "JSON (escaping '<' as '\\u003c') or pass via data-* attributes and build strings in JS."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-javascript-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<script>const msg = `Hello {{ name }}`;</script>",
                secure="<script>const name = {{ name | tojson }};\nconst msg = `Hello ${name}`;</script>",
                notes="Interpolating a safely parsed JS variable inside `${name}` is safe; interpolating server-side template output is not.",
            ),
        ],
    ),
    ContextType.JS_CODE: RemediationAdvice(
        context=ContextType.JS_CODE,
        title="Direct JavaScript Code Execution Context",
        summary="Never place untrusted input directly into executable JavaScript code.",
        why_vulnerable=(
            "Input is evaluated directly as JavaScript syntax. No string escaping can neutralize "
            "arbitrary expressions unless the value is strictly typed (e.g., integer) or JSON-serialized as data."
        ),
        encoding_rule=(
            "If the value must be numeric/boolean, cast and validate it strictly on the server "
            '(e.g., int(val)). Otherwise pass it as JSON data via <script type="application/json"> '
            "or a data-* attribute."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-javascript-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Python / Flask",
                vulnerable="<script>const pageId = {{ page_id }};</script>",
                secure="<script>const pageId = {{ page_id | int }};</script>",
                notes="For non-primitive data, use `| tojson` inside a JSON script block.",
            ),
        ],
    ),
    ContextType.JS_COMMENT: RemediationAdvice(
        context=ContextType.JS_COMMENT,
        title="JavaScript Comment Context",
        summary="Do not interpolate untrusted input into JavaScript comments.",
        why_vulnerable=(
            "A newline (\\n / \\r / U+2028 / U+2029) breaks out of a '//' line comment into executable "
            "JS code, '*/' breaks out of a block comment, and '</script>' closes the script tag."
        ),
        encoding_rule="Remove untrusted user data from JavaScript comments entirely.",
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=OWASP_XSS_CHEAT_SHEET,
        examples=[
            CodeExample(
                language="python",
                framework="Jinja2 / Flask",
                vulnerable="<script>// search term: {{ q }}\nrunSearch();</script>",
                secure="<script>runSearch();</script>",
            ),
        ],
    ),
    ContextType.CSS_STYLE: RemediationAdvice(
        context=ContextType.CSS_STYLE,
        title="CSS / Style Context",
        summary="Validate CSS values against a strict allowlist (e.g., hex color regex); never interpolate raw input into <style> or style=''.",
        why_vulnerable=(
            "Injecting '</style><script>...' breaks out of <style> blocks; in inline style attributes, "
            "unencoded quotes or CSS url()/import directives can lead to XSS or CSS data exfiltration."
        ),
        encoding_rule=(
            "Only allow strictly validated values matching a tight regex (e.g., ^#[0-9a-fA-F]{6}$ for colors) "
            "or map user choices to predefined CSS class names."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; style-src 'self';",
        owasp_ref=f"{OWASP_XSS_CHEAT_SHEET}#output-encoding-for-css-contexts",
        examples=[
            CodeExample(
                language="python",
                framework="Python / Jinja2",
                vulnerable='<div style="color: {{ user_color }}">Hello</div>',
                secure=(
                    "ALLOWED_THEMES = {'blue': 'theme-blue', 'red': 'theme-red'}\n"
                    "theme_class = ALLOWED_THEMES.get(user_color, 'theme-default')\n"
                    '# Template: <div class="{{ theme_class }}">Hello</div>'
                ),
            ),
        ],
    ),
    ContextType.DOM_HTML_SINK: RemediationAdvice(
        context=ContextType.DOM_HTML_SINK,
        title="DOM HTML Injection Sink (innerHTML / document.write / v-html)",
        summary="Replace HTML-parsing DOM sinks with textContent/innerText, or sanitize with DOMPurify.",
        why_vulnerable=(
            "Assigning untrusted data (e.g., from location.search, location.hash, or API responses) to "
            "innerHTML, outerHTML, insertAdjacentHTML, document.write, or React dangerouslySetInnerHTML "
            "invokes the browser's HTML parser and executes embedded scripts/event handlers."
        ),
        encoding_rule=(
            "1. Prefer safe text sinks: element.textContent or document.createTextNode(). "
            "2. If rich HTML is required, sanitize immediately before the sink with DOMPurify.sanitize(dirty). "
            "3. Consider enabling Trusted Types via CSP."
        ),
        csp_recommendation="Content-Security-Policy: require-trusted-types-for 'script';",
        owasp_ref=f"{OWASP_DOM_XSS_CHEAT_SHEET}#rule-1-html-encode-then-javascript-encode-all-untrusted-input",
        examples=[
            CodeExample(
                language="javascript",
                framework="DOM / Vanilla JS",
                vulnerable="document.getElementById('msg').innerHTML = new URLSearchParams(location.search).get('q');",
                secure="document.getElementById('msg').textContent = new URLSearchParams(location.search).get('q') ?? '';",
                notes="If HTML markup is genuinely needed: el.innerHTML = DOMPurify.sanitize(dirtyHtml);",
            ),
            CodeExample(
                language="javascript",
                framework="React",
                vulnerable="<div dangerouslySetInnerHTML={{ __html: bio }} />",
                secure="import DOMPurify from 'dompurify';\n<div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(bio) }} />",
            ),
        ],
    ),
    ContextType.DOM_EXEC_SINK: RemediationAdvice(
        context=ContextType.DOM_EXEC_SINK,
        title="DOM Code Execution Sink (eval / Function / setTimeout string)",
        summary="Eliminate eval(), new Function(), and string-based setTimeout/setInterval with untrusted input.",
        why_vulnerable=(
            "Passing untrusted strings to eval(), new Function(), or setTimeout(str, ms) executes the "
            "input directly as JavaScript with full page privileges."
        ),
        encoding_rule=(
            "Use JSON.parse() for parsing data, pass function references (not strings) to setTimeout/setInterval, "
            "and use lookup tables/switch statements instead of dynamic code evaluation."
        ),
        csp_recommendation="Content-Security-Policy: script-src 'self'; (omit 'unsafe-eval')",
        owasp_ref=OWASP_DOM_XSS_CHEAT_SHEET,
        examples=[
            CodeExample(
                language="javascript",
                framework="DOM / Vanilla JS",
                vulnerable="const data = eval('(' + userJson + ')');\nsetTimeout('notify(' + id + ')', 1000);",
                secure="const data = JSON.parse(userJson);\nsetTimeout(() => notify(id), 1000);",
            ),
        ],
    ),
    ContextType.DOM_URL_SINK: RemediationAdvice(
        context=ContextType.DOM_URL_SINK,
        title="DOM URL Redirection / Navigation Sink (location.href / window.open)",
        summary="Validate URL protocol against an explicit http:/https: allowlist before assigning to location sinks.",
        why_vulnerable=(
            "Assigning untrusted input to location.href, location.assign(), location.replace(), or "
            "window.open() executes JavaScript if the attacker supplies a 'javascript:...' URI."
        ),
        encoding_rule=(
            "Parse the candidate URL with `new URL(input, window.location.origin)` and verify "
            "`['http:', 'https:'].includes(parsed.protocol)` before navigating."
        ),
        csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>';",
        owasp_ref=OWASP_DOM_XSS_CHEAT_SHEET,
        examples=[
            CodeExample(
                language="javascript",
                framework="DOM / Vanilla JS",
                vulnerable="window.location.href = new URLSearchParams(location.search).get('next');",
                secure=(
                    "const raw = new URLSearchParams(location.search).get('next') || '/';\n"
                    "const parsed = new URL(raw, window.location.origin);\n"
                    "if (parsed.protocol === 'http:' || parsed.protocol === 'https:') {\n"
                    "  window.location.assign(parsed.href);\n"
                    "}"
                ),
            ),
        ],
    ),
}

_FALLBACK_REMEDIATION = RemediationAdvice(
    context=ContextType.UNKNOWN,
    title="Unknown / Generic Output Context",
    summary="Apply context-appropriate output encoding and enforce a strict Content-Security-Policy.",
    why_vulnerable="Untrusted data rendered into a browser document without context-aware encoding may permit script injection.",
    encoding_rule="Identify the exact rendering context (HTML, Attribute, JS, URL, CSS) and apply OWASP context-specific encoding.",
    csp_recommendation="Content-Security-Policy: default-src 'self'; script-src 'nonce-<random>'; object-src 'none';",
    owasp_ref=OWASP_XSS_CHEAT_SHEET,
    examples=[],
)


def get_remediation(
    context: ContextType,
    language: Optional[str] = None,
) -> RemediationAdvice:
    """
    Return deterministic remediation advice for `context`.

    When `language` is provided (e.g. 'python', 'php', 'javascript'), matching code
    examples are prioritized first in the returned RemediationAdvice.
    """
    base = _REMEDIATION_DB.get(context, _FALLBACK_REMEDIATION)
    examples = list(base.examples)
    if language:
        lang_norm = language.strip().lower()
        alias_map = {
            "py": "python",
            "jinja": "python",
            "jinja2": "python",
            "django": "python",
            "js": "javascript",
            "ts": "javascript",
            "jsx": "javascript",
            "tsx": "javascript",
            "react": "javascript",
            "vue": "javascript",
            "ejs": "javascript",
        }
        target_lang = alias_map.get(lang_norm, lang_norm)
        examples.sort(key=lambda ex: 0 if ex.language.lower() == target_lang else 1)

    return RemediationAdvice(
        context=base.context,
        title=base.title,
        summary=base.summary,
        why_vulnerable=base.why_vulnerable,
        encoding_rule=base.encoding_rule,
        csp_recommendation=base.csp_recommendation,
        owasp_ref=base.owasp_ref,
        examples=examples,
    )
