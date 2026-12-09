# 03 — A02:2025 Security Misconfiguration

## 1. Tanım ve Önemi
* **Tanım:** Uygulama, framework, sunucu, container, cloud, veritabanı veya güvenlik başlıklarının güvenli olmayan şekilde yapılandırılmasıdır.
* **Neden Yükselişte?** 2025 sürümünde üst sıralara çıkmıştır çünkü modern uygulamalar yalnızca uygulama kodundan oluşmaz; giderek daha fazla **konfigürasyon** ile yönetilir.
* **Genişleyen Güvenlik Yüzeyi:** Reverse proxy, API gateway, object storage, container runtime, Kubernetes manifestleri, framework ayarları, secret yönetimi, HTTP security header'ları ve cloud IAM politikaları birlikte risk yüzeyini oluşturur.
* **Kritik Gerçek:** Kod tamamen güvenli olsa bile production'da debug modunun açık kalması, default hesapların kapatılmaması veya bir cloud bucket'ın public bırakılması saldırgana doğrudan giriş noktası sunar.

---

## 2. Kök Nedenler
Security misconfiguration genellikle kod hatasından değil, **güvenli varsayımların (secure defaults) eksikliğinden** kaynaklanır:
1. Production ortamında **debug modunun** açık kalması
2. **Default admin hesabı** veya varsayılan parolaların kullanılması
3. Gereksiz servis, port, endpoint veya sample uygulamaların açık bırakılması
4. **Directory listing**'in açık olması
5. HTTP **güvenlik header'larının** eksik veya yanlış yapılandırılması
6. Cloud storage bucket'larının herkese açık (**public**) bırakılması
7. XML parser'ın **XXE**'ye izin verecek şekilde yapılandırılması
8. Hata mesajlarının **stack trace, dosya yolu veya secret** bilgisi sızdırması

---

## 3. HTTP Güvenlik Header Örneği

### Güvenli Olmayan Response
Sunucu ve framework sürüm bilgilerini açığa çıkarır, koruyucu başlıklar eksiktir:
```http
HTTP/1.1 200 OK
Server: Apache/2.4.49
X-Powered-By: Express
Content-Type: text/html
```

### Daha Güvenli Response
```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Content-Security-Policy: default-src 'self'
Referrer-Policy: no-referrer
Permissions-Policy: geolocation=()
```
> **Not:** Bu header'lar tek başına uygulamayı %100 güvenli yapmaz; ancak tarayıcı tarafındaki riskleri azaltır ve güvenli varsayılan davranış oluşturur.

---

## 4. Debug Modu Senaryosu
Savunmasız davranış örneği:
```http
GET /api/profile?debug=true HTTP/1.1
Host: vulnerable-app.example
```
```http
HTTP/1.1 500 Internal Server Error
Traceback (most recent call last):
  File "/srv/app/profile.py", line 42, in get_profile
DatabaseError: relation "users_private" does not exist
DB_HOST=10.0.2.15
DB_USER=app_readonly
```
* **Risk:** Bu çıktı saldırgana **teknoloji stack'i, iç ağ IP'si, dosya yolu, tablo/veri yapısı ve veritabanı kullanıcı adını** sızdırır. Bu bilgiler sonraki *injection* veya *access control* saldırılarını büyük ölçüde kolaylaştırır.

---

## 5. Modern ve Güvenli Konfigürasyon Yaklaşımı
Konfigürasyon güvenliği manuel checklist'lerle sınırlı kalmamalı, otomasyona bağlanmalıdır:
* **IaC (Infrastructure as Code)** dosyaları mutlaka code review sürecinden geçmeli.
* **Production ve staging** ortamları aynı güvenlik baseline'ını kullanmalı.
* **Secret değerleri** repository veya container image içinde tutulmamalı.
* **Container image'ları** minimum paketle (minimal base image) oluşturulmalı.
* **Default hesaplar** ve sample uygulamalar tamamen kaldırılmalı.
* **Security header'lar** reverse proxy veya uygulama katmanında merkezi uygulanmalı.
* **Config drift** (yapılandırma kayması) otomatik olarak denetlenmeli.

---

## 6. Test Yaklaşımı
Security misconfiguration testinde şu 8 alan kontrol edilmelidir:
1. HTTP response header kontrolleri
2. Directory listing ve backup dosya taraması
3. Default credential denemeleri
4. Cloud object storage izin (permission) kontrolü
5. Verb tampering ve gereksiz HTTP method kontrolü
6. Error handling ve debug output kontrolü
7. TLS protokol ve cipher suite kontrolü
8. Admin panel, actuator, metrics ve health endpoint erişimi

---

## 7. Savunma Kontrolleri
* Her ortam için **tekrarlanabilir hardening** süreci oluştur.
* Gereksiz özellikleri, servisleri, paketleri ve sample dosyaları kaldır.
* Güvenli baseline'ı **otomasyonla** uygula ve sürekli doğrula.
* Production'da **debug çıktısını kapat** ve **centralized error handling** kullan.
* Secret yönetimi için platform **secret manager** veya **vault** kullan.
* Cloud IAM ve bucket policy ayarlarını **least privilege (en az yetki)** prensibiyle sınırla.

> **Özet Kural:** Security misconfiguration genellikle *"küçük bir ayar"* gibi görünür; ancak saldırgan için keşif (reconnaissance) ve yetki genişletme zincirinin ilk adımıdır.
