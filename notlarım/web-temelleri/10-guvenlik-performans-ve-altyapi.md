# 10 — Güvenlik, Performans ve Destekleyici Web Altyapısı

> [!NOTE]
> **Modül Hedefi:** Modern ve yüksek trafikli bir web uygulamasının yalnızca bir web sunucusu ve veritabanından ibaret olmadığını; **WAF, CDN, Load Balancer, Caching, Connection Pooling, Log/Mail/Session servisleri** ile **Yedekleme & Felaket Kurtarma** bileşenlerinin hem performans hem de güvenlik açısından nasıl birlikte çalıştığını kavramak.

---

## 1. Modern Web Trafik Akışı (Büyük Resim)

```mermaid
flowchart LR
    U["Kullanıcı"] --> CDN["CDN & WAF<br/>(Cloudflare)"]
    CDN --> LB["Load Balancer<br/>(Reverse Proxy)"]
    LB --> APP["Uygulama Sunucuları<br/>(Cache · Session · Pool)"]
    APP --> DB["Veritabanı &<br/>Log / Mail Servisleri"]

    style U fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style CDN fill:#b45309,stroke:#fbbf24,color:#ffffff
    style LB fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style APP fill:#4338ca,stroke:#818cf8,color:#ffffff
    style DB fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

---

## 2. Güvenlik ve Trafik Yönetimi Bileşenleri

### WAF (*Web Application Firewall*)
Web uygulamalarını katman-7 (HTTP/HTTPS) saldırılarına (**SQL Injection, XSS, CSRF, L7 DDoS**) karşı koruyan özel güvenlik duvarıdır. Gelen trafiği sürekli analiz eder, imza ve davranış kurallarına göre zararlı istekleri engeller *(ör. Cloudflare WAF, AWS WAF, ModSecurity)*.

**DDoS Saldırılarına Karşı WAF Stratejileri:**
* **Trafik Analizi:** Anormal istek artışlarını ve belirli kaynaklardan gelen yoğun trafiği tespit eder.
* **Oran Limiti (*Rate Limiting*):** Belirli sürede izin verilen maksimum istek sayısını sınırlar.
* **Coğrafi Bloklama (*Geo-Blocking*):** Saldırı yoğunlaşan ülke/bölgelerden gelen trafiği keser.
* **Davranışsal Bloklama:** Bot ve otomasyon kalıplarını insan davranışından ayırıp engeller.

### Load Balancer (Yük Dengeleyici)
* Gelen trafiği arka plandaki birden fazla uygulama sunucusuna dağıtarak tek bir sunucunun aşırı yüklenmesini önler ve yüksek erişilebilirlik sağlar.
* Aynı zamanda **Reverse Proxy** olarak görev yapar; arka uç sunucuların gerçek IP'lerini gizleyip doğrudan dış erişime kapatır.
* **Kullanım Alanları:** Yüksek trafikli web siteleri, e-ticaret platformları, büyük ölçekli SaaS uygulamaları.

---

## 3. Performans Optimizasyon Teknikleri

### CDN (*Content Delivery Network*)
* Statik ve medya içeriklerini (görseller, videolar, JS/CSS dosyaları) kullanıcılara coğrafi olarak en yakın uç sunuculardan (*Edge Server*) teslim eden dağıtık ağdır.
* Gecikmeyi (*latency*) düşürür, sayfa yükleme hızını artırır ve ana sunucu (*origin server*) üzerindeki bant genişliği yükünü ciddi ölçüde azaltır.

### Caching (Önbellekleme)
* Sık erişilen verilerin veya ağır hesaplama/sorgu sonuçlarının geçici olarak hızlı bellekte (RAM / Redis / Varnish / CDN) saklanmasıdır.
* **Örnek:** Bir haber sitesinin ana sayfasındaki popüler haberlerin önbellekten sunulması, her ziyaretçide veritabanı sorgusu çalıştırma maliyetini ortadan kaldırır.

### Connection Pooling (Bağlantı Havuzu)
* Uygulamanın veritabanıyla her HTTP isteğinde sıfırdan TCP/TLS bağlantısı açıp kapatması büyük gecikme ve CPU maliyeti doğurur.
* **Connection Pooling**, önceden açılmış veritabanı bağlantılarını bir havuzda hazır bekletip istekler arasında yeniden kullanarak veritabanı performansını katlar.

---

## 4. Destekleyici Kurumsal Servisler

### Log Sunucusu (*Centralized Logging / SIEM*)
* Sistemlerin, uygulamaların ve ağ cihazlarının ürettiği logları (`Syslog`, `Windows Event Log` vb.) zaman damgası, kaynak ve olay türüyle tek merkezde toplar ve analiz eder.
* **Amaç:** Güvenlik ihlallerinin erken tespiti, olay müdahalesi (*Incident Response*), hata ayıklama ve performans takibi.
* **Popüler Platformlar:** **ELK Stack** (*Elasticsearch, Logstash, Kibana*) ve **Splunk**.

### Mail Sunucusu
Kurum içi ve dışı e-posta trafiğini yönetir (*ör. Microsoft Exchange, Postfix*).

| Protokol | Varsayılan Port (Açık / Şifreli) | Görevi |
| :--- | :---: | :--- |
| **SMTP** | `25` / `587` (STARTTLS) / `465` | E-posta gönderimi ve sunucular arası aktarım |
| **IMAP** | `143` / `993` (IMAPS) | E-postaları **sunucuda tutarak** çoklu cihazdan senkronize erişim |
| **POP3** | `110` / `995` (POP3S) | E-postaları istemciye **indirip** (çoğunlukla sunucudan silerek) erişim |

### Session Servisi (Oturum Yönetimi)
HTTP durumsuz (*stateless*) olduğu için alışveriş sepeti, giriş durumu ve kullanıcı tercihleri oturum servisleriyle takip edilir:

| Yaklaşım | Nasıl Çalışır? | Öne Çıkan Özellik |
| :--- | :--- | :--- |
| **Redis Session Store** | Sunucu rastgele bir `Session ID` üretir; kullanıcı verisini RAM'deki Redis'te tutar. | Oturum sunucu tarafından anında iptal (*revoke*) edilebilir, çok hızlıdır. |
| **JWT (*JSON Web Token*)** | Kimlik ve yetki bilgisi kriptografik olarak imzalanıp istemcide taşınır. | Durumsuz (*stateless*) ve mikroservisler arasında paylaşımı kolaydır. |

### Yedekleme ve Felaket Kurtarma (*Backup & Disaster Recovery*)
* Donanım arızası, siber saldırı (özellikle **Ransomware**) veya doğal afet durumunda veri kaybını önlemek ve servisi hızla ayağa kaldırmak için kritik altyapıdır.
* **İki Temel Metrik:**
  * **RPO (*Recovery Point Objective*):** En fazla ne kadar veri kaybı tolere edilebilir? (yedekleme sıklığı)
  * **RTO (*Recovery Time Objective*):** Sistem en geç ne kadar sürede tekrar ayağa kalkmalıdır?

---

## 5. Pentest & Güvenlik Perspektifi

> [!WARNING]
> **Altyapı Bileşenlerinde Sık Görülen Saldırı Vektörleri:**
> * **WAF / CDN Atlatma (*Origin IP Discovery*):** Eski DNS kayıtları, SSL sertifika geçmişi veya mail sunucusu üzerinden Cloudflare arkasındaki gerçek sunucu IP'si bulunursa WAF tamamen devre dışı bırakılabilir.
> * **Web Cache Poisoning / Deception:** Yanlış yapılandırılmış önbellek kuralları, bir kullanıcının hassas profil/oturum yanıtının önbelleğe yazılıp başka kullanıcılara sunulmasına yol açabilir.
> * **JWT & Session Zafiyetleri:** Zayıf JWT gizli anahtarı (*weak secret*), `alg: none` kabulü veya `HttpOnly`/`Secure`/`SameSite` bayrakları eksik çerezler hesap ele geçirmeye neden olur.
> * **Log Sunucuları:** Kimlik doğrulamasız açık bırakılmış **Elasticsearch (`9200`)** veya **Kibana (`5601`)** örnekleri tüm sistem loglarını ve hassas tokenları ifşa eder.

---

## 6. Pratik Terminal Komutları

```bash
# Hedefin CDN / WAF ve önbellek (Cache) başlıklarını inceleme
curl -sI https://example.com | grep -iE "cf-ray|cf-cache-status|x-cache|server|via"

# Bir alan adının e-posta sunucularını (MX) ve sahtecilik korumasını (SPF/DMARC) kontrol etme
dig example.com MX +short
dig example.com TXT +short
dig _dmarc.example.com TXT +short
```
