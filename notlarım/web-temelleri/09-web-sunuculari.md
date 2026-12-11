# 09 — Web Sunucuları (Apache, Nginx, IIS, Tomcat)

> [!NOTE]
> **Modül Hedefi:** HTTP/HTTPS isteklerini karşılayıp içerik dağıtan **web sunucularının** çalışma mantığını, en yaygın 4 sunucu yazılımının (`Apache`, `Nginx`, `IIS`, `Tomcat`) yapılandırma temellerini ve web sunucusu katmanındaki **güvenlik / keşif (pentest)** noktalarını kavramak.

---

## 1. Web Sunucusu Nedir?

**Web sunucusu**, internet üzerinden tarayıcılar veya istemciler aracılığıyla gelen **HTTP/HTTPS** isteklerini kabul eden, işleyen ve HTML, CSS, JavaScript, görsel veya dinamik uygulama yanıtlarını geri döndüren yazılımdır.

* **Tarihçe:** İlk web sunucusu (`CERN httpd`), **1990 yılında Tim Berners-Lee** tarafından yalnızca statik HTML sayfalarını sunmak üzere geliştirildi. Günümüzde web sunucuları aynı zamanda **ters proxy (*reverse proxy*)**, **yük dengeleyici (*load balancer*)**, **TLS sonlandırma** ve **önbellekleme (*caching*)** görevlerini de üstlenir.
* **Konfigürasyon Dosyaları:** Sunucunun hangi portu dinleyeceği, hangi dizindeki dosyaları sunacağı (`DocumentRoot`), sanal konak (*Virtual Host*) tanımları, erişim kuralları ve TLS sertifikaları yapılandırma dosyalarında belirlenir.

---

## 2. İstek–Yanıt Döngüsü ve Ters Proxy Akışı

```mermaid
flowchart LR
    U["İstemci<br/>(Tarayıcı)"] -->|"1. HTTP GET"| WS["Web Sunucusu / Proxy<br/>(Nginx · Apache · IIS)"]
    WS -->|"2. Statikse Diskten"| FS["Statik Dosyalar<br/>(HTML · CSS · Img)"]
    WS -->|"2. Dinamikse İlet"| APP["Uygulama Sunucusu<br/>(Node · Go · Tomcat)"]
    WS -.->|"3. 200 OK / 404 Not Found"| U

    style U fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style WS fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style FS fill:#b45309,stroke:#fbbf24,color:#ffffff
    style APP fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

1. **İstek (*Request*):** Tarayıcı girilen URL için bir HTTP isteği oluşturup web sunucusuna gönderir.
2. **İşleme (*Processing*):** Sunucu URL yolunu analiz eder; kaynak statikse doğrudan diskten okur, dinamikse arka plandaki uygulama motoruna (`PHP-FPM`, `Node.js`, `Tomcat` vb.) iletir.
3. **Yanıt (*Response*):** Kaynak bulunursa içerik `200 OK` ile döner; bulunamazsa uygun hata kodu (ör. `404 Not Found` veya `403 Forbidden`) döndürülür.

---

## 3. Yaygın Web Sunucusu Yazılımları

### 1. Apache HTTP Server
Açık kaynaklı, platformlar arası çalışabilen, geniş modül ekosistemine sahip klasik web sunucusudur.
* **Öne Çıkanlar:** Dinamik modül yükleme (`mod_rewrite`, `mod_ssl`, `mod_proxy`), dizin bazlı `.htaccess` yapılandırması ve olgun SSL/TLS desteği.

**Yapılandırma Örneği (`httpd.conf` — Virtual Host):**
```apache
<VirtualHost *:80>
    ServerName www.example.com
    DocumentRoot "/www/example"
    <Directory "/www/example">
        AllowOverride All
        Require all granted
    </Directory>
</VirtualHost>
```

---

### 2. Nginx
Yüksek performanslı web sunucusu, **ters proxy (*reverse proxy*)** ve yük dengeleyicidir.
* **Öne Çıkanlar:** Asenkron, olay tabanlı (*event-driven*) mimarisi sayesinde çok düşük bellek tüketimiyle on binlerce eşzamanlı bağlantıyı yönetir; yerleşik HTTP/2, WebSocket ve SSL/TLS desteği sunar.

**Yapılandırma Örneği (`nginx.conf` — Reverse Proxy):**
```nginx
server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

### 3. Microsoft IIS (*Internet Information Services*)
Windows Server ekosistemine entegre kurumsal web sunucusudur.
* **Öne Çıkanlar:** GUI üzerinden yönetim, `ASP.NET` ile derin entegrasyon, Windows Authentication (NTLM/Kerberos) ve `URL Rewrite` modülleri; ayrıca CLI (`appcmd`) ve PowerShell ile otomatize edilebilir.

**Yapılandırma Örneği (`appcmd` ile yeni site ekleme):**
```powershell
appcmd add site /name:example /bindings:http/*:80:example.com /physicalPath:C:\inetpub\example
```

---

### 4. Apache Tomcat
Java **Servlet** ve **JSP** (*JavaServer Pages*) uygulamalarını çalıştırmak için tasarlanmış hafif ve modüler bir web konteyneridir.
* **Öne Çıkanlar:** Varsayılan olarak `8080` portunda çalışır, Java EE web standartlarını destekler ve genellikle önünde Nginx veya Apache ters proxy ile konumlandırılır.

**Yapılandırma Örneği (`server.xml` — HTTP Connector):**
```xml
<Connector port="8080" protocol="HTTP/1.1"
           connectionTimeout="20000"
           redirectPort="8443" />
```

---

## 4. Web Sunucuları Karşılaştırma Özeti

| Sunucu | Varsayılan Port | Güçlü Yönü / Ekosistem | Tipik Yapılandırma Dosyası |
| :--- | :---: | :--- | :--- |
| **Apache** | `80` / `443` | Modüler yapı, `.htaccess` esnekliği, PHP/LAMP | `httpd.conf`, `apache2.conf`, `.htaccess` |
| **Nginx** | `80` / `443` | Yüksek eşzamanlılık, reverse proxy & load balancing | `nginx.conf`, `/etc/nginx/sites-enabled/` |
| **Microsoft IIS** | `80` / `443` | Windows Server, `.NET` / `ASP.NET`, Active Directory | `applicationHost.config`, `web.config` |
| **Apache Tomcat** | `8080` / `8443` | Java Servlet / JSP uygulama konteyneri | `server.xml`, `tomcat-users.xml` |

---

## 5. Güvenlik ve Performans Optimizasyonu

* **Performans Mimarisi:** Yüksek trafik altında kesintisiz hizmet için **önbellekleme (*caching*)**, **yük dengeleme (*load balancing*)** ve **CDN (*Content Delivery Network* — Cloudflare, Akamai vb.)** katmanları kullanılır.
* **Temel Güvenlik Önlemleri:** DDoS koruması, WAF (*Web Application Firewall*), güncel TLS/HTTPS yapılandırması, düzenli güvenlik yamaları ve gereksiz modüllerin/dizin listelemelerinin kapatılması.

> [!WARNING]
> **Pentest & Yapılandırma Hatası Perspektifi:**
> * **Apache:** `Options Indexes` açık kalırsa **Directory Listing** (dizin içeriği ifşası) oluşur; `AllowOverride All` ve yazılabilir dizin birleşirse `.htaccess` yüklenerek kod çalıştırılabilir.
> * **Nginx:** `location /static { alias /var/www/static/; }` gibi sondaki `/` uyumsuzlukları **Off-by-Slash Path Traversal** (`/static../etc/passwd`) zafiyetine yol açabilir.
> * **IIS:** Eski yapılandırmalarda **IIS Shortname (`~1`)** keşfi ile gizli dosya adları tahmin edilebilir; `web.config` yüklenebiliyorsa RCE elde edilebilir.
> * **Tomcat:** `/manager/html` yönetim paneli zayıf/varsayılan kimlik bilgileriyle açıksa zararlı bir **`.war`** paketi yüklenerek doğrudan sunucuda komut çalıştırılabilir (**RCE**).

---

## 6. Pratik Terminal Komutları

```bash
# Hedef web sunucusunun yazılım ve sürüm başlıklarını (Banner) inceleme
curl -sI https://example.com | grep -iE "server:|x-powered-by:|via:"

# Tomcat yönetim paneli veya yaygın durum uç noktalarını kontrol etme
curl -s -o /dev/null -w "%{http_code}\n" http://target:8080/manager/html
```
