# 01 — Web Temellerine Giriş: WWW, İnternet ve Web Siteleri

> [!NOTE]
> **Modül Hedefi:** Bir web uygulamasını analiz etmeden veya güvenlik testi (pentest / recon) yapmadan önce, İnternet altyapısı ile World Wide Web arasındaki sınırları, URL yapısını ve modern web uygulamalarının temel taşlarını netleştirmek.

---

## 1. İnternet vs. World Wide Web (WWW)

Günlük kullanımda eş anlamlı gibi kullanılan **İnternet** ve **Web**, ağ mimarisinde farklı katmanları ifade eder:

* **İnternet (Altyapı Katmanı):** 1960'ların sonunda ABD Savunma Bakanlığı'nın **ARPANET** projesiyle doğdu. Merkeziyetsiz, paket anahtarlamalı bir ağ olarak tasarlandı; akademik kurumların ve ardından ticari ağların katılımıyla milyarlarca cihazı `TCP/IP` üzerinden birbirine bağlayan küresel omurgaya dönüştü.
* **World Wide Web (Uygulama Katmanı):** **1989** yılında **Tim Berners-Lee** tarafından **CERN**'de tasarlandı. İnternet altyapısı üzerinde çalışan; hiper metin (*hypertext*) dokümanlarını **URL** ile adresleyen, **HTTP** ile taşıyan ve **HTML** ile sunan bir bilgi paylaşım servisidir. İlk web tarayıcısı, ilk sunucu ve ilk web sitesi (`1991`) yine Berners-Lee tarafından geliştirildi.

```mermaid
flowchart LR
    A["İnternet (Altyapı)"] --> B["Web (HTTP / HTTPS)"]
    A --> C["E-posta (SMTP / IMAP)"]
    A --> D["Dosya (FTP / SFTP)"]
    A --> E["DNS (Port 53)"]

    style A fill:#1e3a8a,stroke:#60a5fa,color:#ffffff
    style B fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style C fill:#4338ca,stroke:#818cf8,color:#ffffff
    style D fill:#b45309,stroke:#fbbf24,color:#ffffff
    style E fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

| Katman | Ne Sağlar? | Örnek Protokoller |
| :--- | :--- | :--- |
| **İnternet** | Cihazlar arası paket yönlendirme ve veri iletimi | `IP`, `TCP`, `UDP`, `ICMP` |
| **Web (WWW)** | Tarayıcı veya HTTP istemcileri üzerinden içerik/uygulama sunumu | `HTTP`, `HTTPS`, `WebSocket` |

---

## 2. URL Anatomisi (*Uniform Resource Locator*)

Web üzerindeki her kaynak bir **URL** ile adreslenir. Bir güvenlik araştırmacısı için URL'nin her bileşeni potansiyel bir **girdi noktası** ve **keşif ipucudur**:

```text
https://admin:pass@sub.example.com:8443/api/v1/users?id=42&role=user#profile
\___/   \________/ \_____________/ \__/\___________/ \_____________/ \_____/
Scheme   Userinfo       Host       Port    Path       Query String   Fragment
```

| Bileşen | Açıklama | Pentest / Recon Bakış Açısı |
| :--- | :--- | :--- |
| **Scheme (Protokol)** | İletişim protokolü (`http`, `https`, `ftp`, `file`) | `http` kullanımı trafik dinlemeye (MITM) açıktır; SSRF testlerinde `file://`, `gopher://` gibi şemalar kritiktir. |
| **Userinfo** | İsteğe bağlı kimlik bilgisi (`user:pass@`) | Nadiren görülür; URL parser farklarında SSRF/Open Redirect atlatmalarında kullanılabilir. |
| **Host (Alan Adı / IP)** | Hedef sunucu veya sanal konak (*vhost*) | Subdomain keşfi (`sub.example.com`) saldırı yüzeyini doğrudan büyütür. |
| **Port** | Servisin dinlediği TCP/UDP kapısı (varsayılan `80`/`443`) | Standart dışı portlar (`8080`, `8443`, `3000`) genellikle geliştirme veya yönetim panellerini barındırır. |
| **Path (Yol)** | Sunucudaki kaynak veya API uç noktası | Dizin tarama (*directory fuzzing*) ile gizli uç noktalar (`/admin`, `/backup`) tespit edilir. |
| **Query String** | `?` sonrası `anahtar=değer` parametreleri | SQLi, XSS, IDOR ve parametre manipülasyonu için en yaygın test yüzeyi. |
| **Fragment** | `#` sonrası sayfa içi konum | **Sunucuya gönderilmez**, yalnızca tarayıcıda işlenir (DOM-based XSS bağlamında önemlidir). |

---

## 3. Web Sitesinden Modern Web Uygulamasına Evrim

Web siteleri **HTML** (yapı), **CSS** (görsel stil) ve **JavaScript** (istemci mantığı) üzerine kuruludur. Zamanla basit belge sunucularından karmaşık dağıtık uygulamalara evrilmiştir:

| Aşama | Mimari Özellik | Saldırı Yüzeyi Değişimi |
| :--- | :--- | :--- |
| **Web 1.0 (Statik)** | Sabit HTML dosyaları, sunucu tarafı işlem yok. | Yalnızca sunucu yapılandırma hataları ve bilgi ifşası. |
| **Web 2.0 (Dinamik)** | Veritabanı, kullanıcı oturumları, sunucu tarafı betikler (`PHP`, `ASP.NET`, `JSP`). | SQL Injection, XSS, CSRF, Session Hijacking, dosya yükleme zafiyetleri. |
| **Modern Web (API / SPA)** | Frontend–Backend ayrımı, REST/GraphQL API'ler, JWT, mikroservisler, bulut. | BOLA/IDOR, API yetki atlatma, SSRF, JWT manipülasyonu, tedarik zinciri riskleri. |

---

## 4. Pratik Keşif Komutları

Bir hedef web sitesinin temel bağlantı bilgilerini tarayıcı açmadan doğrudan terminalden inceleyebilirsin:

```bash
# Bir URL'ye temel HTTP HEAD isteği gönderip sunucu başlıklarını görme
curl -I https://example.com

# Yönlendirmeleri (-L) takip ederek ayrıntılı (-v) bağlantı ve yanıt inceleme
curl -vL https://example.com -o /dev/null
```

> [!TIP]
> **Özet Çıkarım:** İnternet otoyoldur, Web bu otoyolda çalışan bir servistir. Bir web uygulamasını anlamaya her zaman **URL bileşenlerini parçalayarak** ve hedefin statik mi yoksa dinamik/API tabanlı mı olduğunu belirleyerek başla.
