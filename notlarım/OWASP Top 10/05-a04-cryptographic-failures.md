# 05 — A04:2025 Cryptographic Failures

## 1. Tanım ve Önemi
* **Tanım:** Hassas verinin eksik, zayıf veya yanlış kriptografi ile korunmasıdır. Hassas veri ifşasına veya doğrudan sistem ele geçirilmesine (*compromise*) yol açabilir.
* **Geniş Bakış Açısı:** Sadece *"şifreleme kullanıldı mı?"* sorusuyla sınırlı değildir. Hangi verinin hassas olduğu, nerede saklandığı, hangi kanaldan taşındığı, hangi anahtarla korunduğu, anahtarın nasıl döndürüldüğü (*key rotation*), parolaların nasıl saklandığı ve log/cache gibi ikincil yüzeylerde veri kalıp kalmadığı birlikte değerlendirilir.
* **Sessiz Tehlike:** Yanlış kriptografi uygulaması uygulamanın çalışmasını bozmaz; sistem normal çalışırken veri sessizce korunmasız kalır.

---

## 2. Kök Nedenler
Kriptografi hataları genellikle algoritmayı bilmemekten değil, **yanlış yerde, yanlış amaçla veya eksik uygulamaktan** doğar:
1. Hassas veriyi **plaintext** (düz metin) saklamak
2. Parolaları şifreleme (*encryption*) veya hızlı hash algoritmalarıyla saklamak
3. **MD5** veya **SHA1** gibi zayıf hash algoritmaları kullanmak
4. **TLS**'i yanlış yapılandırmak veya HTTP fallback bırakmak
5. Secret key'leri **source code** içine gömmek
6. Aynı anahtarı tüm ortam ve tenant'larda ortak kullanmak
7. Rastgele değerler/token'lar için **CSPRNG** yerine tahmin edilebilir PRNG kullanmak
8. Encryption yapıp **integrity (bütünlük)** doğrulaması yapmamak
9. **Cache** veya **log** içinde hassas veri bırakmak

---

## 3. Parola Saklama (Password Storage) Hatası

### Savunmasız Örnek
`SHA-256` hızlı bir hash fonksiyonudur; salt ve work factor içermez, offline brute-force saldırılarına karşı zayıftır:
```python
password_hash = hashlib.sha256(password.encode()).hexdigest()
db.save_user(username, password_hash)
```

### Savunmalı Yaklaşım
Salt ve ayarlanabilir iş yükü (*work factor*) içeren **adaptive** algoritmalar (**Argon2, scrypt, bcrypt, PBKDF2**) kullanılmalıdır:
```python
from argon2 import PasswordHasher

ph = PasswordHasher()
password_hash = ph.hash(password)
db.save_user(username, password_hash)
```

---

## 4. Hassas Veri Sınıflandırması (Sensitive Data Kararı)
*"Her şeyi şifrele"* yaklaşımı pratikte yetersizdir. Önce veri sınıflandırılmalıdır:
* Kimlik bilgileri ve session token'ları
* Parola ve recovery token'ları
* Kredi kartı veya ödeme bilgileri
* Sağlık verileri ve kişisel veriler (PII)
* Ticari sırlar
* API key ve signing key'ler

Her veri sınıfı için ayrı karar verilmelidir: **hangisi hiç saklanmamalı**, hangisi **tokenization** ile tutulmalı, hangisi **at-rest encryption** gerektirir ve hangisi yalnızca bellekte kısa süreli bulunmalıdır?

---

## 5. TLS ve Transport Güvenliği
Tüm hassas trafik TLS ile korunmalıdır; ancak TLS'in varlığı tek başına yeterli değildir:
* Eski protokoller ve zayıf cipher suite'ler kapatılmalı.
* **HSTS** uygulanmalı.
* Sertifika zinciri (**certificate chain**) doğrulanmalı.
* **Internal service-to-service** trafik de şifrelenmeli.
* Hassas HTTP yanıtlarının cache edilmesi engellenmeli.

**Örnek Güvenli Header'lar:**
```http
Strict-Transport-Security: max-age=31536000; includeSubDomains
Cache-Control: no-store
Pragma: no-cache
```

---

## 6. Test Yaklaşımı
Cryptographic failure incelemesinde şu 7 temel soru sorulmalıdır:
1. Hassas veri nerede saklanıyor ve nasıl korunuyor?
2. Parola hash algoritması **adaptive** mi?
3. **Key management** (anahtar yaşam döngüsü) nasıl yapılıyor?
4. Secret değerleri repository, image, log veya crash dump içinde sızıyor mu?
5. TLS konfigürasyonu güncel ve güçlü mü?
6. Encryption yanında **integrity** kontrolü (*authenticated encryption*) var mı?
7. Token ve parola sıfırlama linkleri yeterli **entropy**'ye sahip mi?

---

## 7. Savunma Kontrolleri
* **Veri Minimizasyonu:** Hassas veriyi gerekmiyorsa hiç saklama.
* **Adaptive Hashing:** Parolalar için **Argon2, scrypt, bcrypt veya PBKDF2** kullan.
* **Secret Yönetimi:** Secret değerlerini kod yerine **secret manager** içinde tut.
* **Anahtar İzolasyonu:** **Key rotation** ve ortam ayrımı (*environment separation*) uygula.
* **Veri Sınıfına Göre Şifreleme:** At-rest ve in-transit şifreleme gereksinimlerini veri sınıfına göre belirle.
* **Authenticated Encryption:** Gizlilik ile bütünlüğü birlikte sağlayan şifreleme modları (örn. AES-GCM) kullan.
* **Cache Kontrolü:** Hassas yanıtlarda `Cache-Control: no-store` ile önbelleklemeyi kapat.

> **Özet Kural:** Kriptografi hataları sessizdir — uygulama sorunsuz çalışıyor görünür, ancak gerçek etki veri sızdığında veya bir token tahmin edildiğinde ortaya çıkar.
