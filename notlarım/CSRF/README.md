# CSRF (Cross-Site Request Forgery) — Çalışma Notları

Bu klasör, PortSwigger Web Security Academy CSRF modülüne ait yapılandırılmış ders notlarını konu bazlı ayrı dosyalar hâlinde içerir.

## İçerik Dizini

| # | Konu | Kısa Açıklama | Dosya |
| :---: | --- | --- | --- |
| **1** | **CSRF Temelleri** | CSRF nedir, etki alanı, 3 temel koşul, PoC oluşturma, iletim yöntemleri ve temel savunmalar | [01-csrf-temelleri.md](01-csrf-temelleri.md) |
| **2** | **XSS vs CSRF** | XSS ile CSRF farkları, tek yönlü vs. çift yönlü zafiyetler ve CSRF token'larının XSS üzerindeki etkisi | [02-xss-vs-csrf.md](02-xss-vs-csrf.md) |
| **3** | **CSRF Token Doğrulamasını Atlatma** | CSRF token yapısı ve 5 yaygın doğrulama hatası (metod değişimi, token silme, global havuz, non-session cookie, double submit) | [03-csrf-token-dogrulama-bypass.md](03-csrf-token-dogrulama-bypass.md) |
| **4** | **SameSite Çerez Kısıtlamaları ve Bypass** | Site vs. Origin farkı, Strict/Lax/None seviyeleri, method override, client-side redirect gadget'ları ve kardeş alan adları | [04-samesite-cookie-kisitlamalari-ve-bypass.md](04-samesite-cookie-kisitlamalari-ve-bypass.md) |
| **5** | **Referer Tabanlı CSRF Savunmaları ve Bypass** | HTTP Referer başlığı, başlığı gizleme (`meta referrer`), zayıf domain kontrolleri ve `Referrer-Policy: unsafe-url` | [05-referer-tabanli-csrf-savunmalari-ve-bypass.md](05-referer-tabanli-csrf-savunmalari-ve-bypass.md) |
| **6** | **CSRF Önleme ve Savunma Rehberi** | Güvenli CSRF token üretimi/iletimi/doğrulaması, `SameSite=Strict` politikası ve cross-origin/same-site izolasyonu | [06-csrf-onleme-ve-savunma-rehberi.md](06-csrf-onleme-ve-savunma-rehberi.md) |
