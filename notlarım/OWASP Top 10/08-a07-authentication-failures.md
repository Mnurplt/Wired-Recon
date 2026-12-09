# 08 — A07:2025 Authentication Failures

## 1. Tanım ve Önemi
* **Tanım:** Sistemin geçersiz veya yanlış kullanıcıyı meşru kullanıcı gibi kabul etmesine neden olan kimlik doğrulama hatalarıdır.
* **Kapsam:** Yalnızca login ekranı değildir; **registration, password reset, MFA enrollment, session rotation, remember-me token, API token, SSO callback ve logout** akışlarının tamamı authentication güvenliğinin parçasıdır.
* **Saldırgan Yaklaşımı:** Saldırgan çoğu zaman parolayı doğrudan "kırmak" yerine zayıf recovery akışını, uzun token ömrünü, kullanıcı adı ayrımını (*enumeration*) veya otomasyona açık login endpoint'ini hedefler.

---

## 2. Kök Nedenler
Authentication hataları çoğunlukla şu eksikliklerden kaynaklanır:
1. **Default veya zayıf credential** kullanımı
2. **Brute force** ve **credential stuffing** korumasının olmaması
3. Kritik işlemlerde **MFA** zorunluluğunun bulunmaması
4. **Password reset** (parola kurtarma) akışının zayıf olması
5. **Session ID**'nin login sonrasında yenilenmemesi (*session fixation*)
6. Session token'ın URL içinde veya client tarafından erişilebilir alanda taşınması
7. **Logout** sonrasında token'ın geçerli kalması
8. **JWT** `aud`, `iss`, `exp` (expiry) veya `scope` kontrollerinin eksik olması

---

## 3. Tipik Saldırı Senaryoları

### A. Credential Stuffing
Saldırgan başka veri ihlallerinden sızmış kullanıcı adı/parola listelerini login endpoint'inde otomatik olarak dener:
```http
POST /login HTTP/1.1
Host: vulnerable-app.example
Content-Type: application/json

{
  "username": "alex@example.com",
  "password": "Winter2026!"
}
```
*Rate limit, breached password kontrolü, MFA veya bot detection yoksa geçerli hesaplar ele geçirilir.*

### B. Username Enumeration
Farklı hata mesajları saldırgana hangi kullanıcı adlarının sistemde kayıtlı olduğunu sızdırır:
* **Savunmasız:**
  * `unknown@example.com` -> `401 Unauthorized` (`Message: User does not exist`)
  * `valid@example.com` -> `401 Unauthorized` (`Message: Invalid password`)
* **Savunmalı (Eşitlenmiş Yanıt):**
  ```http
  HTTP/1.1 401 Unauthorized
  Message: Invalid username or password
  ```

### C. Session Fixation
Login öncesinde bilinen bir `session_id`'nin login sonrasında da geçerli kalmasıdır:
1. Saldırgan kurbana bildiği bir `session_id` içeren link gönderir.
2. Kurban bu oturumla giriş (login) yapar.
3. Uygulama login sonrasında `session_id`'yi yenilemez.
4. Saldırgan aynı `session_id` ile kurbanın hesabına erişir.

> **Kural:** Başarılı login sonrasında `session_id` mutlaka yenilenmelidir (**session regeneration**).

---

## 4. Savunma Kontrolleri
* **MFA:** Kritik hesaplar ve hassas işlemler için çok faktörlü kimlik doğrulamayı zorunlu kıl.
* **Default Credential Engeli:** Varsayılan parolalarla deploy edilmesini engelle.
* **Breached Password Kontrolü:** Sızmış parola listelerine karşı kayıt ve parola değişikliğinde kontrol yap.
* **Otomasyon Koruması:** Rate limit, exponential backoff ve bot detection uygula.
* **Enumeration Koruması:** Login, password reset ve registration yanıtlarını (mesaj ve zamanlama açısından) eşitle.
* **Güvenli Recovery Token:** Password reset token'larını **kısa ömürlü, tek kullanımlık ve yüksek entropy'li** üret.
* **Session Güvenliği:**
  * Login sonrası `session_id`'yi yenile.
  * Cookie'lerde **`Secure`, `HttpOnly`, `SameSite`** bayraklarını kullan.
  * Logout ve idle timeout sonrasında sunucu tarafında **token invalidation** uygula.
* **Merkezi JWT Doğrulama:** `aud`, `iss`, `exp`, `scope` ve imza kontrollerini merkezi olarak doğrula.

> **Özet Kural:** Authentication güvenliği yalnızca parola karmaşıklığı değildir; güvenli session yönetimi, recovery akışı, otomasyon koruması ve MFA birlikte ele alınmalıdır.
