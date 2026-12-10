# 06 — Application Programming Interface (API)

> [!NOTE]
> **Modül Hedefi:** Modern web ve mobil uygulamaların veri omurgası olan **API** mimarilerini (`REST`, `SOAP`, `GraphQL`, `WebSocket`) ayırt etmek, ham istek formatlarını okumak ve API odaklı güvenlik risklerini (**OWASP API Security**) tanımak.

---

## 1. API Nedir?

**Application Programming Interface (API)**, farklı yazılım bileşenlerinin belirli bir sözleşme (*contract*) çerçevesinde veri ve işlev paylaşmasını sağlayan arayüzdür. Modern uygulamalarda Frontend (SPA / mobil) ile Backend (iş mantığı + veritabanı) arasındaki tek iletişim köprüsüdür.

---

## 2. Başlıca API Mimarileri

### 1. REST (*Representational State Transfer*)
HTTP protokolünün doğal semantiğini (metotlar + durum kodları + kaynak URL'leri) kullanan, **durumsuz (*stateless*)** tasarım modelidir. CRUD işlemlerini doğrudan HTTP metotlarıyla eşler (`POST` → Create, `GET` → Read, `PUT/PATCH` → Update, `DELETE` → Delete) ve çoğunlukla **JSON** taşır.

```http
GET /users/123 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer <JWT_TOKEN>
```
* **Uç nokta:** `https://api.example.com/users/123`

### 2. SOAP (*Simple Object Access Protocol*)
HTTP (veya SMTP) üzerinde yalnızca **XML** mesajları taşıyan, katı şema tanımlarına (**WSDL**) ve yerleşik güvenlik/işlem standartlarına (`WS-Security`) sahip protokoldür. Bankacılık ve eski/kurumsal sistemlerde yaygındır.

```xml
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ser="http://example.com/service">
   <soapenv:Header/>
   <soapenv:Body>
      <ser:GetUser>
         <userId>123</userId>
      </ser:GetUser>
   </soapenv:Body>
</soapenv:Envelope>
```
* **Uç nokta:** `https://api.example.com/soap` *(WSDL şeması genellikle `?wsdl` parametresiyle incelenebilir.)*

### 3. GraphQL
Facebook tarafından geliştirilen, tek bir uç noktadan (`/graphql`) istemcinin tam olarak istediği alanları seçebildiği sorgu dilidir. **Over-fetching** (gereksiz fazla veri çekme) ve **under-fetching** (eksik veri için ardışık istek atma) problemlerini çözer.

```graphql
query {
  user(id: "123") {
    name
    email
  }
}
```
* **Uç nokta:** `https://api.example.com/graphql`

### 4. WebSocket
İstemci ile sunucu arasında tek bir TCP bağlantısı üzerinden **tam çift yönlü (*full-duplex*) ve kalıcı** iletişim kanalı açar (`ws://` veya TLS ile `wss://`). Sunucu, istemciden yeni istek beklemeden anlık veri itebilir (*push*).

```mermaid
flowchart LR
    C1["İstemci"] -->|"HTTP: İstek"| S1["Sunucu"]
    S1 -->|"Yanıt (Kapanır)"| C1

    C2["İstemci"] <-->|"WebSocket: Sürekli Çift Yönlü Kanal"| S2["Sunucu"]

    style C1 fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style S1 fill:#b45309,stroke:#fbbf24,color:#ffffff
    style C2 fill:#4338ca,stroke:#818cf8,color:#ffffff
    style S2 fill:#0f766e,stroke:#2dd4bf,color:#ffffff
```

```javascript
const socket = new WebSocket('ws://api.example.com/socket');

socket.onopen = () => {
    console.log('WebSocket connection successful.');
    socket.send('Hello server!');
};
socket.onmessage = (event) => console.log('Message from server:', event.data);
socket.onclose = () => console.log('WebSocket connection closed.');
socket.onerror = (error) => console.error('WebSocket error:', error);
```

---

## 3. API Mimarileri Karşılaştırması

| Kriter | REST | SOAP | GraphQL | WebSocket |
| :--- | :--- | :--- | :--- | :--- |
| **Protokol** | HTTP / HTTPS | HTTP, SMTP vb. | HTTP / HTTPS | WS / WSS |
| **Veri Formatı** | JSON (çoğunlukla) / XML | Yalnızca XML | JSON | Metin (JSON) / Binary |
| **Endpoint Yapısı** | Kaynak başına ayrı URL (`/users/123`) | Genellikle tek servis URL'si | Tek endpoint (`/graphql`) | Tek kanal URL'si (`/socket`) |
| **Keşif / Dokümantasyon** | Swagger / OpenAPI (`/swagger.json`, `/openapi.json`) | WSDL (`/service?wsdl`) | **Introspection** sorgusu | Tarayıcı Network → WS sekmesi |
| **Tipik Zafiyet Odakları** | BOLA/IDOR, Mass Assignment, BFLA | **XXE** (XML External Entity), XML Injection | Introspection ifşası, Batching / DoS, yetki atlatma | CSWSH (Cross-Site WebSocket Hijacking), yetkisiz kanal dinleme |

---

## 4. Yaygın Gerçek Dünya API Ekosistemi

| Kategori | Popüler API'ler | Ne İşe Yarar? |
| :--- | :--- | :--- |
| **Sosyal Medya** | Facebook Graph API, Twitter (X) API, Instagram Graph API | Gönderi/medya yönetimi, etkileşim ve analitik verileri. |
| **Harita & Konum** | Google Maps API, OpenStreetMap API, Mapbox API | Harita gömme, rota hesaplama, konum bazlı arama. |
| **Ödeme Sistemleri** | PayPal API, Stripe API, Square API | Güvenli ödeme tahsilatı, abonelik ve faturalandırma. |
| **Hava Durumu** | OpenWeather API, Weatherstack API, AccuWeather API | Anlık, tahminsel ve tarihsel meteorolojik veriler. |

---

## 5. API Güvenliği ve Pratik Test Komutları

API'ler doğrudan veri katmanına ulaştığı için **OWASP API Security Top 10** çerçevesinde şu kontroller hayati önem taşır:
* **Güçlü Kimlik Doğrulama & Nesne Bazlı Yetkilendirme (BOLA/IDOR):** `GET /users/123` isteğinde `123` yerine `124` yazıldığında başka kullanıcının verisi dönmemelidir.
* **Hız Sınırlama (*Rate Limiting*):** Kaba kuvvet, OTP denemesi ve kaynak tüketimi (DoS) saldırılarını önler.
* **Şifreli İletişim:** Tüm API trafiği `HTTPS` / `WSS` üzerinden akmalıdır.
* **Şema & Hata Sıkılaştırma:** Üretim ortamında gereksiz Swagger/OpenAPI uç noktaları veya GraphQL Introspection kapatılmalıdır.

```bash
# 1. REST API testi (Bearer token + JSON yanıtı)
curl -s https://api.example.com/users/123 -H "Authorization: Bearer <TOKEN>"

# 2. Yaygın OpenAPI/Swagger dokümantasyon yollarını kontrol etme
curl -sI https://api.example.com/swagger.json https://api.example.com/openapi.json

# 3. GraphQL Introspection (şema keşfi) sorgusu gönderme
curl -s -X POST https://api.example.com/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{ __schema { types { name } } }"}'
```
