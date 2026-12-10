# Wired Recon — XSS Context Tespit ve Otomatik Çözüm Öneri Motoru: Teknik Mimari ve Çalışma Raporu

Bu belge, `Wired Recon` bünyesinde geliştirilen hibrit (**DAST + SAST + Snippet**) XSS bağlam (context) tespit ve deterministik çözüm öneri motorunun **her adımda nasıl çalıştığını**, **neleri kontrol ettiğini**, **tespit algoritmalarını**, **hangi yapıların neden seçildiğini** ve **kullanılan yazılım mimarisi ile tasarım desenlerini** ayrıntılı olarak açıklar.

---

## 1. Üst Düzey Mimari ve Kullanılan Tasarım Desenleri

Araç, tek bir monolitik betik yerine **Katmanlı Mimari (Layered Architecture)** ve **Paylaşılan Çekirdek (Shared Kernel)** yaklaşımıyla tasarlanmıştır. Dinamik tarayıcı (DAST), statik tarayıcı (SAST) ve tekil kod parçası (Snippet) analizörü farklı kaynaklardan girdi alsa da, **tüm bağlam tespiti ve çözüm üretimi aynı merkezi çekirdekten geçer**.

```mermaid
flowchart TD
    CLI["CLI Orkestratörü (recon.py)"] --> DAST["DAST Tarayıcı (dast_scanner.py)"]
    CLI --> SAST["SAST Tarayıcı (sast_scanner.py)"]
    CLI --> SNIP["Snippet Analizörü (sast_scanner.py)"]

    DAST --> PARSER["Paylaşılan Çekirdek: HTML/JS/CSS State-Machine Parser (context_parser.py)"]
    SAST --> PARSER
    SNIP --> PARSER

    PARSER --> MODELS["Veri Modelleri / DTO (models.py)"]
    MODELS --> REM["Deterministik Remediation Motoru (remediation.py)"]
    REM --> PRES["Sunum & Dışa Aktarım (presenter.py / core/report.py)"]
```

### Kullanılan Yazılım Mimarisi & Tasarım Desenleri

| Desen / Mimari | Nerede Kullanıldı? | Neden Bu Desen Seçildi? |
|---|---|---|
| **Shared Kernel (Paylaşılan Çekirdek)** | [`context_parser.py`](../modules/xss/context_parser.py), `remediation.py` | Hem canlı HTTP yanıtları (DAST) hem de kaynak kod/template'ler (SAST) aynı sözdizimsel bağlam motorunu ve OWASP çözüm tabanını paylaşır; kod tekrarı ve tutarsızlık önlenir. |
| **Finite State Machine (Sonlu Durum Makinesi)** | `_tokenize_html_spans()` ve `analyze_js_context()` | Regex iç içe `<script>`, tırnak kaçışları (`\"`), template literal (`${...}`) ve HTML yorumlarında kırılır. Durum makinesi deterministik ve `O(n)` karmaşıklığında tam bağlam takibi sağlar. |
| **DTO (Data Transfer Objects) & Strongly-Typed Enums** | [`models.py`](../modules/xss/models.py) | `ContextType` ve `Severity` Enum'ları ile `@dataclass` modelleri katmanlar arası sözleşmeyi (contract) netleştirir; serbest string hatalarını engeller. |
| **Rule-Based Knowledge Base (Kural Tabanlı Motor)** | `_REMEDIATION_DB`, `CRITICAL_CHARS_BY_CONTEXT` | Offline, sıfır halüsinasyon, %100 tekrarlanabilir ve birim testlerle doğrulanabilir çözüm üretimi sağlar. |
| **Dependency Injection (Bağımlılık Enjeksiyonu)** | `scan_url_for_xss_context(..., session=...)` | DAST tarayıcısına dışarıdan `aiohttp.ClientSession` (veya testlerde mock session) enjekte edilebilir; gerçek ağ trafiği olmadan tam uçtan uca offline test imkânı verir. |
| **Bounded Concurrency (Sınırlı Eşzamanlılık)** | `asyncio.Semaphore` (`dast_scanner.py`) | Çok parametreli hedeflerde soket tükenmesini ve hedef sunucuyu boğmayı engeller; `Wired Recon` ana mimarisiyle birebir uyumludur. |
| **Separation of Concerns (Sorumlulukların Ayrılması)** | `models`, `context_parser`, `dast_scanner`, `sast_scanner`, `remediation`, `presenter` | Her modül tek bir sorumluluk üstlenir; yeni bir dil, yeni bir rapor formatı veya yeni bir tarama modu diğer katmanlara dokunmadan eklenebilir. |

---

## 2. Veri Modelleri ve Paket Yapısı

Paket [`modules/xss/`](../modules/xss/__init__.py) altında 6 ana modülden oluşur:

```mermaid
classDiagram
    class XSSFinding {
        +str mode
        +str source
        +str parameter_or_sink
        +ContextType context
        +Severity severity
        +int line
        +int column
        +str snippet
        +ProbeResult probe
        +List~str~ headers_notes
        +RemediationAdvice remediation
        +to_dict() Dict
    }
    class ProbeResult {
        +List~str~ raw_chars
        +Dict~str,str~ encoded_chars
        +List~str~ stripped_chars
        +List~str~ dangerous_unencoded
    }
    class RemediationAdvice {
        +ContextType context
        +str title
        +str summary
        +str why_vulnerable
        +str encoding_rule
        +str csp_recommendation
        +str owasp_ref
        +List~CodeExample~ examples
    }
    class CodeExample {
        +str language
        +str framework
        +str vulnerable
        +str secure
        +str notes
    }
    XSSFinding --> ProbeResult
    XSSFinding --> RemediationAdvice
    RemediationAdvice --> CodeExample
```

> [!NOTE]
> `ContextType(str, Enum)` ve `Severity(str, Enum)` sınıflarının `str` miras alması sayesinde hem tip güvenliği korunur hem de JSON / SARIF / Markdown serileştirmelerinde okunabilir değerler doğrudan üretilir.

---

## 3. Adım Adım Çalışma Akışı ve Tespit Algoritmaları

### Adım 1: CLI Girişi ve Mod Yönlendirme ([`recon.py`](../recon.py))

1. Kullanıcı `--xss-url` (DAST) ve/veya `--xss-code` (SAST) parametreleriyle aracı çağırır.
2. `recon.py`, `xss_only_mode` kontrolü yapar:
   - Eğer yalnızca XSS bayrakları verildiyse ve `-t/--target` belirtilmediyse, araç geleneksel port/subdomain taramasını zorunlu kılmaz ve kullanıcıdan hedef domain istemez.
   - Eğer `-t/--target` ve diğer recon modülleriyle birlikte verildiyse, recon ve XSS taraması aynı akışta çalışır ve tek raporda birleşir.
3. Çıktı uzantısına (`.json`, `.html`, `.md`, `.sarif`) veya `--format` bayrağına göre ilgili rapor üreticisi seçilir.

---

### Adım 2: Çekirdek Context Parser Nasıl Çalışır? ([`context_parser.py`](../modules/xss/context_parser.py))

#### Neden BeautifulSoup / lxml / Regex Yerine Özel Offset-Tracking Tokenizer?
- **BeautifulSoup / lxml** HTML'i DOM ağacına dönüştürürken tırnaksız attribute'ları tırnaklar, bozuk HTML'i otomatik "düzeltir" ve **orijinal karakter ofsetlerini (satır/sütun) kaybeder**. Oysa `<input value=USER>` (tırnaksız) ile `<input value="USER">` (çift tırnaklı) güvenlik açısından tamamen farklıdır.
- **Regex** ise `<script>` içindeki `var s = "</div>"` gibi dizeleri gerçek HTML kapanışı sanabilir veya `<!-- ... -->` içindeki etiketleri aktif sanabilir.
- **Çözüm:** Kaynak metni değiştirmeden baştan sona tek geçişte tarayan, her sözdizimsel bölgeyi `(start, end, ContextType, tag_name, attr_name, quote_char)` span'larına ayıran özel bir **HTML State-Machine Tokenizer** + **JS Mini-Lexer** kullanılır.

#### HTML Durum Makinesi (`_tokenize_html_spans`) Adımları
1. Bir sonraki `<` karakterine kadar olan her şey `HTML_TEXT` olarak işaretlenir.
2. `<!--` görülürse `-->` bulunana kadar `HTML_COMMENT` span'ı oluşturulur.
3. `<!` veya `<?` (DOCTYPE / processing instruction) `>` karakterine kadar atlanır.
4. `</...>` kapanış etiketi `HTML_TAG_OR_ATTR_NAME` olarak kaydedilir.
5. Açılış etiketi `<tag ...>` içinde:
   - Etiket adı (`tag_name`) okunur → marker buradaysa `HTML_TAG_OR_ATTR_NAME`.
   - Attribute döngüsü başlar:
     - Attribute adı (`attr_name`) okunur → marker buradaysa `HTML_TAG_OR_ATTR_NAME`.
     - `=` varsa değerin tırnak stiline bakılır: `"..."` (çift tırnak), `'...'` (tek tırnak) veya tırnaksız.
     - `_classify_attribute_context()` öncelik sırasıyla sınıflandırır:
       1. `attr_name` `on` ile başlıyorsa (`onclick`, `onerror`, `onload` vb.) → **`HTML_ATTR_EVENT`** (iç içe HTML + JS).
       2. `attr_name` `URL_ATTRIBUTES` kümesindeyse (`href`, `src`, `action`, `formaction`, `data`, `xlink:href`, `srcdoc` vb.) → **`HTML_ATTR_URL`** (`javascript:` riski).
       3. `attr_name == "style"` ise → **`CSS_STYLE`**.
       4. Aksi halde tırnak stiline göre **`HTML_ATTR_DOUBLE`**, **`HTML_ATTR_SINGLE`** veya **`HTML_ATTR_UNQUOTED`**.
6. Açılış etiketi `>` ile kapandığında (ve self-closing `/>` değilse):
   - `<script>` ise kapanış `</script>` etiketine kadar olan ham blok alınır. Marker bu bloktaysa **JS Mini-Lexer** (`analyze_js_context`) devreye girer.
   - `<style>` ise `</style>`'a kadar **`CSS_STYLE`**.
   - `<textarea>`, `<title>`, `<xmp>` gibi RCDATA etiketleri ise kapanış etiketine kadar **`HTML_TEXT`**.

#### JS Mini-Lexer (`analyze_js_context`) Durum Geçişleri

```mermaid
stateDiagram-v2
    [*] --> CODE
    CODE --> SINGLE_QUOTE : "'"
    SINGLE_QUOTE --> CODE : "'" (kaçırılmamış)
    CODE --> DOUBLE_QUOTE : '"'
    DOUBLE_QUOTE --> CODE : '"' (kaçırılmamış)
    CODE --> TEMPLATE : "`"
    TEMPLATE --> CODE : "`" (kaçırılmamış)
    TEMPLATE --> CODE : "${" (yığına 0 ekle)
    CODE --> TEMPLATE : "}" (yığın 0 ise pop)
    CODE --> LINE_COMMENT : "//"
    LINE_COMMENT --> CODE : "\n"
    CODE --> BLOCK_COMMENT : "/*"
    BLOCK_COMMENT --> CODE : "*/"
```

- Ters eğik çizgi kaçışları (`\"`, `\'`, `` \` ``) her string durumunda 2 karakter atlayarak doğru işlenir.
- ES6 template literal içindeki `${ ... }` ifadeleri `template_brace_stack` yığını ile takip edilir:
  - `` `hello MARKER` `` → **`JS_TEMPLATE_LITERAL`**
  - `` `hello ${MARKER}` `` → **`JS_CODE`**
  - `` `hi ${user.name}, MARKER` `` → `${...}` kapandıktan sonra tekrar **`JS_TEMPLATE_LITERAL`**.

---

### Adım 3: Dinamik Analiz (DAST) Nasıl Çalışır? (`dast_scanner.py`)

```mermaid
sequenceDiagram
    participant DAST as DAST Scanner
    participant Target as Hedef Web Uygulaması
    participant Parser as Context Parser

    DAST->>Target: 1. İstek: param=wxss9f3a1c2d (Zararsız Canary)
    Target-->>DAST: HTTP Yanıtı + Başlıklar (Content-Type, CSP, nosniff)
    DAST->>Parser: detect_contexts_in_html(body, canary)
    Parser-->>DAST: Tüm yansıma bağlamları (ör. HTML_TEXT + JS_STRING_SINGLE)

    Note over DAST,Target: Yansıma varsa 2. aşamaya geçilir (tek kompakt prob)
    DAST->>Target: 2. İstek: param=wxp...Z0<Z1>Z2"Z3'Z4`Z5/Z6\Z7(Z8)Z9:Z10;Z11 Z12wxs...
    Target-->>DAST: HTTP Yanıtı
    DAST->>DAST: parse_filter_probe_response() -> raw / encoded / stripped analizi
    DAST->>DAST: Severity hesaplama + OWASP Remediation eşleştirme
```

#### Neleri Kontrol Eder?
1. **Canary Enjeksiyonu:** Her parametreye `wxss<8-hex>` şeklinde zararsız, WAF tetiklemeyen benzersiz bir işaretçi gönderilir. Aynı parametre sayfada birden fazla yerde yansıyorsa her biri ayrı ayrı tespit edilir.
2. **Çarpışmasız Kompakt Karakter Probu (`build_filter_probe`):**
   - 12 kritik karakter (`<`, `>`, `"`, `'`, `` ` ``, `/`, `\`, `(`, `)`, `:`, `;`, boşluk) `Z0`..`Z12` işaretçileri arasında **tek bir HTTP isteğiyle** gönderilir.
   - `Z0..Z12` ayırıcıları HTML entity'leri (`&lt;`, `&#x27;`) ve JS Unicode kaçışları (`\u003c`) ile çakışmadığı için her karakterin `raw`, `encoded` veya `stripped` durumu hatasız ayrıştırılır.
3. **Bağlama Özgü Tehlike Kontrolü (`CRITICAL_CHARS_BY_CONTEXT`):**
   - Her bağlamda kritik karakter seti farklıdır (ör. `HTML_TEXT` için `<`/`>`, `HTML_ATTR_URL` için `:`, `HTML_ATTR_UNQUOTED` için boşluk/`>`/`/`).
4. **HTTP Güvenlik Başlıkları (`analyze_security_headers`):**
   - `Content-Type`, `X-Content-Type-Options: nosniff` ve `Content-Security-Policy` (`unsafe-inline`, `unsafe-eval`) incelenir.

---

### Adım 4: Statik Analiz (SAST) Nasıl Çalışır? (`sast_scanner.py`)

1. **Template Placeholder Tekniği (`_detect_template_context`):** Template ifadesi (`{{ var }}`, `<?= $x ?>`) kaynak metinde aynı uzunlukta `XXX...` ile değiştirilerek çekirdek parser'a beslenir; ofsetler ve tırnak dengesi bozulmaz.
2. **Autoescape'in Yetersiz Kaldığı Bağlamlar (`AUTOESCAPE_INSUFFICIENT_CONTEXTS`):** `| safe` olmasa bile `{{ var }}` ifadesi `<script>`, `href=`, `onclick=` veya tırnaksız attribute içindeyse raporlanır; `<div>{{ title }}</div>` veya `{{ u | tojson }}` gibi güvenli kullanımlar raporlanmaz.
3. **Yanlış Pozitif Önleme:** Dosya uzantısına göre kural izolasyonu (ör. JSX `{{ __html: x }}` vs Jinja2), `DOMPurify.sanitize` tanıma ve taint source (`location.search`, `URLSearchParams`) korelasyonu.

---

### Adım 5: Deterministik Çözüm Öneri Motoru (`remediation.py`) & Raporlama (`presenter.py`, [`core/report.py`](../core/report.py))

- Her `ContextType` için OWASP XSS Prevention Cheat Sheet uyumlu kök neden, encoding/sanitization kuralı, CSP direktifi ve dile göre önceliklendirilmiş *Vulnerable vs Secure* kod örnekleri üretilir.
- Çıktılar Rich terminal panelleri, JSON, Markdown, HTML (`html.escape` korumalı) ve CI/CD uyumlu **SARIF v2.1.0** formatında sunulur.

---

## 4. Adım Adım Geliştirme ve Test Planı (PR Commit Akışı)

1. **Commit 1:** Mimari doküman (`docs/xss-engine-architecture.md`) + `models.py` + `context_parser.py` + HTML/JS/CSS bağlam birim testleri.
2. **Commit 2:** Deterministik OWASP Remediation motoru (`remediation.py`) + kural/dil önceliklendirme testleri.
3. **Commit 3:** Dinamik DAST tarayıcı (`dast_scanner.py`) + offline mock HTTP & filtre probu testleri.
4. **Commit 4:** Statik SAST tarayıcı (`sast_scanner.py`) + template & DOM sink testleri.
5. **Commit 5:** Rich sunucu & SARIF (`presenter.py`) + `recon.py` CLI, `core/report.py` ve `pyproject.toml` entegrasyonu.
