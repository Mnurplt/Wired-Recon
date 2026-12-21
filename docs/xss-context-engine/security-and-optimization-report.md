# Wired Recon XSS Motoru (Faz 1–3) — Güvenlik ve Optimizasyon Test Raporu

Bu rapor, [`cli/modules/xss/`](../../cli/modules/xss/) paketinin (**Faz 1: Çekirdek Parser & Remediation**, **Faz 2: DAST**, **Faz 3: SAST**) tamamı üzerinde yürütülen **güvenlik sıkılaştırma (hardening)**, **ReDoS dayanıklılığı**, **eşzamanlılık sınırı** ve **ölçeklenebilirlik / performans** testlerinin sonuçlarını ve testler sırasında tespit edilip giderilen **2 gerçek mühendislik bulgusunu** belgeler.

---

## 1. Yönetici Özeti

| Kategori | Durum | Öne Çıkan Bulgu / Sonuç |
|---|---|---|
| **ReDoS (Regex DoS) Testleri** | Geçti (8/8) | 50 KB–100 KB bozuk/kapanmamış girdilerin tamamı **7–76 ms** içinde tamamlandı; katastrofik backtracking yok. |
| **Güvenlik Atlatma (Bypass) Testi** | 1 Açık Bulundu & Giderildi | `DOMPurify.sanitize` ifadesinin `//` veya `/* */` JS yorumunda geçmesiyle DOM XSS uyarısının bastırılması açığı kapatıldı. |
| **SAST Ölçeklenebilirlik (Optimizasyon)** | 1 Darboğaz Bulundu & Giderildi | 300 satırlık (600 ifadeli) şablon taraması `O(E * N)` → `O(N + E log S)` optimizasyonuyla **3,302.64 ms → 26.01 ms** (**127x hızlanma**). |
| **DAST Eşzamanlılık Sınırı** | Geçti | 25 parametreli URL'de `concurrency_limit=5` ile eşzamanlı aktif istek sayısı tam olarak **5** ile sınırlandı. |
| **HTML Parser Verimi** | Geçti | 10 KB → 100 KB → 500 KB HTML dokümanlarında doğrusal `O(N)` ölçeklenme (~**2.4–3.8 MB/s** saf Python). |
| **Toplam Test Paketi** | **240/240 PASSED** | 16 güvenlik/performans regresyon testi + tüm Faz 1–4 testleri geçti; `ruff check cli` **0 hata**. |

---

## 2. Tespit Edilip Giderilen 2 Kritik Bulgu

### Bulgu 1 (Güvenlik): `DOMPurify.sanitize` Yorum Satırı Atlatması (Comment Spoofing)
- **Konum:** [`cli/modules/xss/sast_scanner.py`](../../cli/modules/xss/sast_scanner.py)
- **Tespit:** Önceki sürümde `if "DOMPurify.sanitize" in line_text:` kontrolü tüm satır üzerinde düz alt-dize araması yapıyordu. Bu nedenle şu tür gerçek bir DOM XSS zafiyeti yanlışlıkla bastırılıyordu (False Negative):
  ```javascript
  el.innerHTML = userInput; // TODO: wrap with DOMPurify.sanitize(userInput)
  el.innerHTML = /* DOMPurify.sanitize(x) */ userInput;
  ```
- **Çözüm:** `_strip_js_comments_on_line()` ile satırdaki `// ...` ve `/* ... */` yorumları temizlendikten sonra yalnızca gerçek çağrı (`\bDOMPurify\.sanitize\s*\(`) kontrol edilecek şekilde sıkılaştırıldı.
- **Doğrulama:** Yorum içindeki `DOMPurify.sanitize` artık bulgu üretiyor (`findings=1`), gerçek `DOMPurify.sanitize(userInput)` çağrısı ise doğru biçimde bastırılıyor (`findings=0`).

### Bulgu 2 (Performans): SAST Şablon Taramasında Karesel `O(E * N)` Darboğaz
- **Konum:** [`cli/modules/xss/sast_scanner.py`](../../cli/modules/xss/sast_scanner.py) ve [`cli/modules/xss/context_parser.py`](../../cli/modules/xss/context_parser.py)
- **Tespit:** Bir şablon dosyasında `E` adet ifade (`{{ ... }}`, `<?= ... ?>`, `<%- ... %>`) bulunduğunda `_detect_template_context()` her ifade için tüm `N` baytlık dosyayı baştan tokenize ediyordu. 300 satırlık (22 KB, 600 ifadeli) bir şablonda süre **3.3 saniyeye** çıkıyordu.
- **Çözüm:**
  1. [`context_parser.py`](../../cli/modules/xss/context_parser.py) içinde span araması doğrusal `O(S)` döngüden **`bisect_right`** ikili aramasına (`O(log S)`) geçirildi ve önceden hesaplanmış span önbelleği desteği (`_spans`, `_span_starts`) eklendi.
  2. [`sast_scanner.py`](../../cli/modules/xss/sast_scanner.py) içinde `_mask_all_template_expressions()` ile dosyadaki tüm şablon ifadeleri **tek bir `O(N)` geçişte** aynı uzunlukta `'X'` yer tutucularla maskelendi; HTML/JS tokenizer dosya başına **en fazla 1 kez** (lazy) çalıştırıldı.

#### Önce / Sonra (Before vs After) SAST Performans Ölçümü

| Test Şablonu | Önce (Karesel `O(E * N)`) | Sonra (Doğrusal `O(N + E log S)`) | Hızlanma |
|---|---:|---:|---:|
| 20 satır (1.5 KB, 40 ifade) | `12.43 ms` | **`1.90 ms`** | **6.5x** |
| 100 satır (7.3 KB, 200 ifade) | `299.81 ms` | **`9.06 ms`** | **33.1x** |
| 300 satır (22.0 KB, 600 ifade) | `3,302.64 ms` | **`26.01 ms`** | **127.0x** |

---

## 3. Yürütülen Tüm Güvenlik ve Dayanıklılık Testleri

### A. ReDoS ve Patolojik Girdi Stres Testleri
Tüm regex ve durum makinesi geçişleri, kapanmamış/aşırı uzun girdilerle test edildi:

| Patolojik Senaryo | Girdi Boyutu | Süre | Sonuç |
|---|---:|---:|---|
| Kapanmamış Jinja2 (`{{ aaa...`) | 50 KB | `8.30 ms` | Güvenli |
| Kapanmamış Handlebars (`{{{ aaa...`) | 50 KB | `10.98 ms` | Güvenli |
| Kapanmamış EJS (`<%- aaa...`) | 50 KB | `14.88 ms` | Güvenli |
| Kapanmamış PHP (`<?php echo aaa...`) | 50 KB | `6.97 ms` | Güvenli |
| Kapanmamış HTML yorumu (`<!-- ---...`) | 50 KB | `13.60 ms` | Güvenli |
| Kapanmamış `<script>` tek tırnak | 100 KB | `13.35 ms` | Güvenli |
| Kapanmamış jQuery `.html(` | 50 KB | `6.87 ms` | Güvenli |
| Tek etikette 20.000 attribute | 80 KB | `75.70 ms` | Güvenli |

### B. Diğer Güvenlik ve Sınır Kontrolleri
- **HTML Yorumu İçinde `<script>` ve Self-Closing `<script src="..." />`:** Durum makinesinin yanlışlıkla JS moduna geçmediği ve sonraki `<div>MARKER</div>` ifadesini doğru biçimde `HTML_TEXT` olarak sınıflandırdığı doğrulandı.
- **Bozuk UTF-8 / Binary Dosya Dayanıklılığı:** Null byte (`\x00`) ve geçersiz UTF-8 baytları içeren `.html` dosyası çökmeden okunup içindeki `{{ bio | safe }}` zafiyeti tespit edildi.
- **Saldırgan Snippet Serileştirme Güvenliği:** ANSI kaçış dizileri, Rich markup (`[bold red]`) ve `<script>` içeren yansımaların `XSSFinding.to_dict()` ile geçerli JSON'a sorunsuz dönüştüğü doğrulandı.
- **DAST Prob Penceresi DoS Koruması:** 200 KB'lık eşleşmeyen yanıt gövdesinde `parse_filter_probe_response` 512 baytlık pencere sınırı sayesinde `< 100 ms` içinde güvenli biçimde `None` döndü.
- **DAST Eşzamanlılık (`asyncio.Semaphore`) Garantisi:** 25 parametreli hedef taramasında `concurrency_limit=5` iken eşzamanlı aktif istek sayısı en fazla `5` olarak gözlemlendi.

---

## 4. Kalıcı Test Paketi

Tüm bu güvenlik ve performans güvenceleri [`cli/tests/test_xss_security_and_performance.py`](../../cli/tests/test_xss_security_and_performance.py) dosyasında kalıcı regresyon testlerine dönüştürülmüştür.
