# 05 — Frontend ve Backend Mimarisi

> [!NOTE]
> **Modül Hedefi:** Bir web uygulamasının istemci tarafında (**Frontend**) ve sunucu tarafında (**Backend**) hangi teknolojilerle çalıştığını, bu iki katmanın nasıl haberleştiğini ve her katmana özgü **saldırı yüzeylerini** ayırt edebilmek.

---

## 1. Tam Katmanlı Web Mimarisi (*Full-Stack Flow*)

Modern web uygulamaları sorumluluk ayrımı için iki ana dünyaya bölünür: kullanıcının tarayıcısında çalışan **Frontend** ve sunucuda çalışan **Backend**.

```mermaid
flowchart LR
    F["Frontend<br/>(HTML · CSS · JS)"] <-->|"HTTP / API"| W["Web Sunucusu<br/>(Nginx / Apache)"]
    W <--> B["Backend<br/>(Go · Node · Python · PHP)"]
    B <--> D["Veritabanı<br/>(SQL / NoSQL)"]

    style F fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style W fill:#b45309,stroke:#fbbf24,color:#ffffff
    style B fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style D fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

---

## 2. Frontend (İstemci Tarafı)

Frontend, tarayıcının indirip çalıştırdığı tüm kaynaklardır. Bu nedenle Frontend kodunun tamamı (HTML, CSS, JS, source map dosyaları) son kullanıcı tarafından **görülebilir ve değiştirilebilir**.

### Temel Teknolojiler
* **HTML (*HyperText Markup Language*):** Sayfanın yapısal iskeletini (`<h1>`, `<form>`, `<input>`, `<script>`) tanımlar.
* **CSS (*Cascading Style Sheets*):** Sayfanın görsel tasarımını (renk, font, grid/flex yerleşimi) kontrol eder.
* **JavaScript:** Sayfayı dinamik kılar. Tarayıcının bellek içi belge ağacı olan **DOM (*Document Object Model*)** üzerinden elemanları günceller, olayları dinler ve arka planda API'lere `fetch()` / `XHR` istekleri gönderir.

### Örnek: HTML + CSS + JavaScript Entegrasyonu

#### `index.html`
```html
<!DOCTYPE html>
<html>
<head>
    <title>Home</title>
    <link rel="stylesheet" type="text/css" href="style.css">
</head>
<body>

<h1>Hello World!</h1>
<button id="showMessage">Show Message</button>
<p id="message"></p>

<script src="script.js"></script>
</body>
</html>
```

#### `style.css`
```css
body {
    font-family: Arial, sans-serif;
    margin: 20px;
    padding: 20px;
    background-color: #f0f0f0;
}
h1 { color: #333; }
#message { color: green; margin-top: 20px; }
```

#### `script.js`
```javascript
document.getElementById("showMessage").onclick = function() {
    document.getElementById("message").innerHTML = "Welcome!";
};
```

> [!WARNING]
> **Kod İnceleme Gözüyle (`innerHTML` Tehlikesi):** Yukarıdaki örnekte `innerHTML` sabit bir metin (`"Welcome!"`) yazıyor. Ancak `innerHTML`'e doğrudan kullanıcıdan gelen (ör. URL parametresi) bir veri atanırsa **DOM-based XSS** zafiyeti oluşur. Güvenli alternatif `textContent` kullanmaktır.

### Yaygın Frontend Framework ve Kütüphaneleri

| Teknoloji | Geliştirici / Tür | Mimari & Kullanım |
| :--- | :--- | :--- |
| **React** | Meta / Kütüphane | Bileşen (*component*) tabanlı, Virtual DOM; Tek Sayfa Uygulamaları (**SPA**) için en yaygın seçenek. |
| **Angular** | Google / Framework | TypeScript tabanlı, tam donanımlı MVC/bileşen çatısı; büyük kurumsal projeler. |
| **Vue.js** | Topluluk / Framework | Hafif, esnek, kolay öğrenilen yapı; küçük ve orta ölçekli projeler. |

* **SSR (*Server-Side Rendering*) vs. CSR (*Client-Side Rendering*):** SSR'da HTML sunucuda üretilip gönderilir; CSR (SPA) uygulamalarda tarayıcı JS paketini indirir ve veriyi REST/GraphQL API'lerinden çeker. *(SPA uygulamalarında JS bundle dosyalarını incelemek gizli API uç noktalarını keşfetmek için çok etkilidir!)*

---

## 3. Backend (Sunucu Tarafı)

Backend; iş mantığı, veritabanı erişimi, kimlik doğrulama ve yetkilendirme süreçlerini yöneten sunucu katmanıdır. İstemciden gelen istekleri alır, işler ve güvenli bir yanıt döner.

### Backend Dilleri ve Popüler Framework'ler

| Dil | Popüler Framework'ler | Öne Çıkan Özellikler | Tipik Dosya/İz |
| :--- | :--- | :--- | :--- |
| **Go (Golang)** | `net/http`, **Fiber**, **Echo** | Derlenmiş, yüksek performanslı, yerleşik eşzamanlılık (*goroutines*), düşük bellek tüketimi. | Tek binary, hızlı REST/mikroservisler |
| **JavaScript (Node.js)** | Express, NestJS, Fastify | Sunucu tarafında JS; olay tabanlı, **non-blocking I/O** modeli. | `X-Powered-By: Express`, `package.json` |
| **Python** | **Django**, **Flask**, FastAPI | Okunabilirlik; Django tam donanımlı (ORM/Admin), Flask minimalist mikro-framework. | `csrftoken`, `sessionid` çerezleri |
| **Ruby** | **Ruby on Rails** | *Convention over Configuration* ve *DRY* prensipleriyle hızlı geliştirme. | `_app_session` çerezi |
| **PHP** | **Laravel**, Symfony | Dinamik web'in en yaygın betik dili (WordPress temeli); Laravel modern MVC çatısı. | `PHPSESSID`, `laravel_session`, `.php` |

#### Örnek: Go + Fiber ile Minimalist HTTP Sunucusu
```go
package main

import "github.com/gofiber/fiber/v2"

func main() {
    app := fiber.New()

    app.Get("/", func(c *fiber.Ctx) error {
        return c.SendString("Hello World!")
    })

    app.Listen(":3000")
}
```

---

## 4. Pentest / Recon Perspektifi: Teknoloji Parmak İzi (*Fingerprinting*)

Bir web uygulamasına bakarken hangi Frontend/Backend yığınının kullanıldığını tespit etmek, test stratejisini doğrudan belirler:

```bash
# 1. Yanıt başlıklarından ve çerezlerden backend teknolojisini tespit etme
curl -sI https://example.com | grep -iE "server:|x-powered-by:|set-cookie:"

# 2. Sayfa içindeki JavaScript dosyalarını listeleyip gizli API endpoint'lerini arama
curl -s https://example.com | grep -oE 'src="[^"]+\.js"'
```

* **Frontend Zafiyet Yüzeyi:** XSS (Reflected / Stored / DOM), CSRF, Clickjacking, JS içinde unutulan API anahtarları, CORS hataları.
* **Backend Zafiyet Yüzeyi:** SQL/NoSQL Injection, Command Injection, SSTI (Server-Side Template Injection), SSRF, Deserialization, IDOR/BOLA, kırık kimlik doğrulama.

> [!TIP]
> **Altın Kural:** Frontend doğrulaması (`maxlength`, `disabled` butonlar, JS regex kontrolü) yalnızca kullanıcı deneyimi içindir ve `DevTools` veya `Burp Suite` ile anında geçilir. Gerçek güvenlik yalnızca **Backend**'de sağlanır.
