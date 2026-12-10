# 04 — Hypertext Transfer Protocol (HTTP & HTTPS)

> [!NOTE]
> **Modül Hedefi:** Web güvenliğinin omurgası olan HTTP istek/yanıt yapısını, metotları, başlıkları, durum kodlarını ve HTTPS (TLS) el sıkışma sürecini ham protokol düzeyinde okuyup manipüle edebilmek.

---

## 1. HTTP Evrimi

**HTTP (*Hypertext Transfer Protocol*)**, istemci ile sunucu arasındaki metin/medya alışverişini düzenleyen uygulama katmanı protokolüdür.

| Sürüm | Yıl / RFC | Taşıma | Temel Fark |
| :--- | :--- | :--- | :--- |
| **HTTP/0.9** | 1989–1990 (CERN) | TCP | Yalnızca `GET` ve ham HTML; başlık veya durum kodu yok. |
| **HTTP/1.0** | 1996 (RFC 1945) | TCP | Başlıklar, durum kodları, farklı içerik türleri; her istek yeni TCP bağlantısı açar. |
| **HTTP/1.1** | 1997 (RFC 2616) | TCP | `Host` başlığı (sanal barındırma), `keep-alive` kalıcı bağlantı; pentest proxy'lerinde en yaygın format. |
| **HTTP/2** | 2015 | TCP | İkili (*binary*) çerçeveleme, tek bağlantıda çoklama (*multiplexing*), başlık sıkıştırma (HPACK). |
| **HTTP/3** | Güncel | UDP (QUIC) | TCP kaynaklı *head-of-line blocking* sorununu çözer; yerleşik TLS 1.3 ve daha hızlı bağlantı kurulumu. |

---

## 2. HTTPS ve TLS El Sıkışması (*Handshake*)

**HTTPS**, HTTP trafiğini **TLS** (*Transport Layer Security* — eski adıyla SSL) tüneli içine alarak üç temel güvenlik özelliği sağlar:
1. **Gizlilik (*Confidentiality*):** Trafik şifrelenir, ağ dinleyicileri içeriği okuyamaz.
2. **Bütünlük (*Integrity*):** Verinin yolda değiştirilmediği garanti edilir.
3. **Kimlik Doğrulama (*Authentication*):** Dijital sertifika ile gerçekten hedef sunucuya bağlanıldığı doğrulanır.

```mermaid
flowchart LR
    C["Tarayıcı"] -->|"1. ClientHello"| S["Sunucu (443)"]
    S -->|"2. Sertifika + Genel Anahtar"| C
    C -->|"3. Oturum Anahtarı"| S
    C <==>|"4. Şifreli HTTP Trafiği"| S

    style C fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style S fill:#0f766e,stroke:#2dd4bf,color:#ffffff
```

> [!TIP]
> **Recon İpucu (Sertifika SAN Alanı):** Bir sunucunun TLS sertifikasındaki **Subject Alternative Name (SAN)** alanı, aynı sunucuda barındırılan diğer alt alan adlarını (*subdomains*) doğrudan ifşa edebilir:
> ```bash
> openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -text | grep -A1 "Subject Alternative Name"
> ```

---

## 3. HTTP İsteği (Request) Anatomisi

Her HTTP isteği 4 parçadan oluşur: **İstek Satırı (Metot + Yol + Sürüm)**, **Başlıklar (Headers)**, **Boş Satır (`\r\n`)** ve opsiyonel **Gövde (Body)**.

```http
GET /index.html HTTP/1.1
Host: www.example.com
Cookie: SESSIONID=badb655ebd99ed6c8e58c0a1aab44eb9

```

* **Satır 1:** `GET` metodu, `/index.html` yolu, `HTTP/1.1` sürümü.
* **Satır 2 (`Host`):** Aynı IP'de birden fazla web sitesi barındırılırken (*Virtual Hosting*) sunucunun hangi siteyi döneceğini belirler.
* **Satır 3 (`Cookie`):** Oturum kimliğini sunucuya geri taşır.

### HTTP İstek Metodları (*Verbs*)

| Metot | İşlev | Body | Safe | Idempotent | Pentest Notu |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `GET` | Kaynağı okur. | Yok | Evet | Evet | Hassas veriler (şifre/token) URL'de taşınırsa loglara düşer. |
| `POST` | Veri gönderir / kaynak oluşturur. | Var | Hayır | Hayır | Form, login, API oluşturma işlemlerinin ana metodu. |
| `PUT` | Kaynağı oluşturur veya tamamen değiştirir. | Var | Hayır | Evet | Yanlış yapılandırılmış sunucularda doğrudan dosya yüklemeye (Web Shell) yol açabilir. |
| `PATCH` | Kaynağın bir kısmını günceller. | Var | Hayır | Hayır | Mass Assignment (ör. `role: admin` ekleme) testlerinde önemlidir. |
| `DELETE` | Kaynağı siler. | Opsiyonel | Hayır | Evet | Yetki kontrolü (IDOR/BOLA) eksikse kritik veri kaybı yaratır. |
| `HEAD` | Yalnızca yanıt başlıklarını döner. | Yok | Evet | Evet | Bazen `GET` için konulan yetki/WAF kurallarını atlatmak (*HTTP Verb Tampering*) için test edilir. |
| `OPTIONS` | Desteklenen metotları listeler. | Yok | Evet | Evet | `Allow` başlığıyla `PUT`/`DELETE` gibi riskli metotların açık olup olmadığını gösterir. |
| `CONNECT` | Proxy üzerinden tünel kurar. | Yok | Hayır | Hayır | Açık proxy (*Open Proxy*) yapılandırmalarında istismar edilebilir. |
| `TRACE` | İsteği yanıt gövdesinde geri yansıtır. | Yok | Evet | Evet | **Cross-Site Tracing (XST)** riski nedeniyle üretimde kapatılmalıdır. |

---

## 4. Kritik İstek Başlıkları (*Request Headers*)

```http
GET /api/info HTTP/1.1
Host: example.com
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/89.0.4389.82
Accept: application/json
Accept-Language: en-US,en;q=0.5
Authorization: Token secret123
Cache-Control: no-cache
Connection: keep-alive
Referer: https://www.google.com/
Pragma: no-cache
```

| Başlık | Görevi | Güvenlik / Test Notu |
| :--- | :--- | :--- |
| `Host` | Hedef sanal sunucu adı. | **Host Header Injection** ve **VHost Fuzzing** (gizli alt alan adı keşfi) için kullanılır. |
| `User-Agent` | İstemci yazılım bilgisi. | Bazı WAF'lar varsayılan araç başlıklarını (`curl`, `sqlmap`) engeller; değiştirilebilir. |
| `Accept` | Kabul edilen MIME türleri. | `application/json` vs `text/html` değiştirilerek farklı yanıt/hata formatları tetiklenebilir. |
| `Accept-Language` | Tercih edilen dil. | Çok dilli uygulamalarda şablon/dosya seçimi yapan yerlerde girdi noktası olabilir. |
| `Authorization` | Kimlik doğrulama bilgisi (`Bearer`, `Basic`, `Token`). | `Basic` yalnızca Base64 kodludur, şifreli değildir; mutlaka HTTPS gerektirir. |
| `Referer` | Önceki sayfanın URL'si. | Zayıf CSRF korumalarında kontrol edilir; kolayca sahtelenebilir. |
| `Content-Type` | Gövde veri formatı (`application/json`, `multipart/form-data`). | Sunucunun ayrıştırıcısını (*parser*) değiştirmek için (ör. JSON ↔ XML / XXE) test edilir. |
| `Cache-Control` / `Pragma` | Önbellekleme kuralları. | Yanlış önbellek yapılandırmaları hassas kullanıcı verisinin sızmasına (*Web Cache Deception*) yol açabilir. |
| `Connection` | TCP bağlantı ömrü (`keep-alive` / `close`). | Tek bağlantıda ardışık istek performansını yönetir. |

---

## 5. İstek Gövdesi (*Request Body*) Örneği (`multipart/form-data`)

Dosya yükleme ve karmaşık form gönderimlerinde her alan bir `boundary` sınırıyla ayrılır:

```http
POST /v1/photos/upload HTTP/1.1
Host: api.myphotos.com
x-api-key: API_KEY
Content-Length: 232
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW

------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="file"; filename="my_photo.jpg"
Content-Type: image/jpeg

(binary image data)
------WebKitFormBoundary7MA4YWxkTrZu0gW--
```

---

## 6. HTTP Yanıtı (*Response*) ve Durum Kodları

```http
HTTP/1.1 200 OK
Date: Sun, 28 Mar 2023 10:15:00 GMT
Content-Type: application/json
Server: Apache/2.4.39 (Unix) OpenSSL/1.1.1c PHP/7.3.6
Content-Length: 1024

{
    "name": "John Doe",
    "email": "johndoe@example.com"
}
```

> [!WARNING]
> **Banner Grabbing / Bilgi İfşası:** Yanıttaki `Server: Apache/2.4.39 ... PHP/7.3.6` veya `X-Powered-By` başlıkları, saldırgana hedef sürüme özel bilinen **CVE**'leri araması için doğrudan bilgi verir.

### Durum Kodları Referansı

| Grup | Kod | Anlamı | Kısa Açıklama |
| :--- | :---: | :--- | :--- |
| **1xx (Bilgi)** | `100` / `101` / `102` / `103` | Continue / Switching Protocols / Processing / Early Hints | İsteğin ara aşamalarını veya protokol yükseltmesini (WebSocket) bildirir. |
| **2xx (Başarı)** | `200` | OK | İstek başarılı, içerik gövdede döner. |
| | `201` | Created | Yeni kaynak oluşturuldu. |
| | `202` | Accepted | İstek kabul edildi, asenkron işlenecek. |
| | `204` / `205` | No Content / Reset Content | İşlem başarılı, gövde boş / görünüm sıfırlanmalı. |
| **3xx (Yönlendirme)** | `301` / `302` | Moved Permanently / Found | Kalıcı / geçici yönlendirme (`Location` başlığına bak). |
| | `303` / `307` | See Other / Temporary Redirect | `303` `GET`'e çevirir; `307` orijinal metodu korur. |
| | `304` | Not Modified | Kaynak değişmedi, önbellekteki sürüm geçerli. |
| **4xx (İstemci Hatası)** | `400` | Bad Request | Sözdizimi veya parametre hatalı. |
| | `401` | Unauthorized | Kimlik doğrulama (*Authentication*) eksik veya geçersiz. |
| | `403` | Forbidden | Kimlik bilinse bile yetki (*Authorization*) reddedildi. |
| | `404` | Not Found | Kaynak mevcut değil (veya gizleniyor). |
| | `405` | Method Not Allowed | Kullanılan HTTP metodu desteklenmiyor (`Allow` başlığını incele). |
| **5xx (Sunucu Hatası)** | `500` | Internal Server Error | Sunucu tarafında yakalanmamış hata (Injection testlerinde önemli sinyal!). |
| | `501` | Not Implemented | Sunucu istenen metodu/işlevi desteklemiyor. |
| | `502` / `503` / `504` | Bad Gateway / Service Unavailable / Gateway Timeout | Ara sunucu (proxy) veya arka uç servis erişim/zaman aşımı hataları. |

---

## 7. Pratik `curl` Komutları (HTB Tarzı Hızlı Başvuru)

```bash
# 1. Desteklenen HTTP metotlarını kontrol etme (OPTIONS)
curl -i -X OPTIONS https://example.com/

# 2. JSON gövdeli POST isteği ve Authorization başlığı gönderme
curl -i -X POST https://api.example.com/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"secret"}'

# 3. Virtual Host (VHost) testi — aynı IP'ye farklı Host başlığı gönderme
curl -s -H "Host: admin.example.com" http://93.184.216.34/

# 4. Dosya yükleme (multipart/form-data)
curl -i -X POST https://api.example.com/v1/photos/upload \
  -H "x-api-key: API_KEY" \
  -F "file=@./my_photo.jpg"
```
