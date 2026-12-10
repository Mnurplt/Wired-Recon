# 02 — İstemci ve Sunucu Modeli (Client–Server)

> [!NOTE]
> **Modül Hedefi:** Web trafiğinin iki ucu olan **İstemci (Client)** ve **Sunucu (Server)** arasındaki sorumluluk sınırlarını, statik/dinamik yanıt üretimini ve bu modelin güvenlik açısından ne anlama geldiğini kavramak.

---

## 1. İstemci–Sunucu Mimarisi

Web uygulamalarının tamamı **İstemci–Sunucu (Client–Server)** modeline dayanır:
* **İstemci (Client):** Kaynak veya işlem talep eden taraf (tarayıcılar: Chrome, Firefox, Safari; CLI araçları: `curl`, `ffuf`, Python `requests`; mobil uygulamalar).
* **Sunucu (Server):** 7/24 istek dinlemek, işlemek ve yanıt döndürmek üzere yapılandırılmış makine veya yazılım (`Nginx`, `Apache`, `Microsoft IIS`, `Caddy`).

**Neden bu model kullanılır?**
* **Merkezi veri ve mantık:** Veriler tek bir güvenilir merkezde tutulur; güncelleme ve erişim kontrolü kolaylaşır.
* **Kaynak verimliliği:** İstemci tarafında ağır işlem gerekmez; sunucu kaynakları yalnızca istek geldiğinde tüketilir.

---

## 2. İstek–Yanıt Yaşam Döngüsü

Tarayıcıya `www.example.com` yazıldığında arka planda gerçekleşen akış, istenen kaynağın **statik** ya da **dinamik** olmasına göre farklılaşır:

```mermaid
flowchart LR
    C["İstemci<br/>(Tarayıcı / curl)"] -->|"1. HTTP İsteği"| S["Web Sunucusu<br/>(Nginx / Apache)"]
    S -->|"2. Dinamikse"| DB["Uygulama &<br/>Veritabanı"]
    DB -->|"3. Veri"| S
    S -->|"4. HTML / JSON Yanıtı"| C

    style C fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style S fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style DB fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

---

## 3. Statik vs. Dinamik İçerik

| Özellik | Statik İçerik | Dinamik İçerik |
| :--- | :--- | :--- |
| **Üretim Yöntemi** | Sunucu diskindeki dosya olduğu gibi gönderilir. | Her istekte sunucu tarafında kod çalışır ve yanıt anlık oluşturulur. |
| **Teknolojiler** | Saf `HTML`, `CSS`, statik `JS`, görseller | `PHP`, `Python`, `Go`, `Node.js`, `Java`, `.NET` + DBMS |
| **Kişiselleştirme** | Her kullanıcıya aynı dosya döner. | Oturuma, role ve isteğe göre değişir (sepet, profil, panel). |
| **Tipik Zafiyetler** | Hassas dosya ifşası (`.env`, `.git`, yedekler) | Injection (SQLi, SSTI, Command Injection), AuthZ/IDOR |

---

## 4. HTTP'nin Durumsuz (*Stateless*) Doğası ve Oturumlar

HTTP protokolü **durumsuz (*stateless*)** çalışır; yani sunucu, bir önceki isteği gönderen istemciyi doğal olarak hatırlamaz.

* Kullanıcı giriş yaptıktan sonra sayfalar arasında gezinirken kimliğinin korunması için istemci her istekte bir **oturum belirteci** taşır:
  * **Cookie + Server-Side Session:** Sunucu oturumu bellekte/Redis'te tutar, istemciye yalnızca `SESSIONID` çerezini verir.
  * **Token (JWT vb.):** Kimlik ve yetki bilgisi imzalı bir belirteç içinde `Authorization: Bearer <token>` başlığıyla taşınır.

> [!WARNING]
> **Pentest Perspektifi — İstemciye Asla Güvenme (*Never Trust the Client*):**
> İstemci tarafı tamamen kullanıcının (ve dolayısıyla saldırganın) kontrolündedir. Tarayıcıdaki gizli form alanları (`<input type="hidden">`), JavaScript doğrulamaları, çerez değerleri ve HTTP başlıkları `Burp Suite` veya `curl` ile saniyeler içinde değiştirilebilir. Tüm güvenlik kontrolleri **sunucu tarafında** yapılmalıdır.

---

## 5. Pratik: İstemci Rolünü Manuel Üstlenmek

Tarayıcı olmadan bir istemci gibi davranıp sunucuyla doğrudan konuşmak, web trafiğini anlamanın en hızlı yoludur:

```bash
# HTTP GET isteği gönderme ve hem istek (>) hem yanıt (<) başlıklarını görme
curl -v http://example.com

# Özel bir Cookie ve User-Agent ile istemci isteğini özelleştirme
curl -s -H "User-Agent: CustomClient/1.0" -b "SESSIONID=test123" https://example.com/
```
