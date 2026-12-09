# 11 — A10:2025 Mishandling of Exceptional Conditions

## 1. Tanım ve Önemi
* **2025 Sürümünün Yeni Kategorisi:** Beklenmeyen durumlar (*abnormal conditions*), hatalı exception yönetimi, mantık hataları (*logical errors*) ve **failing open** davranışlarının güvenlik açığına dönüşmesini ele alır.
* **Temel Prensip:** Güvenli bir sistem yalnızca normal akışta değil; veritabanı koptuğunda, yetki servisi yanıt vermediğinde, ödeme yarıda kaldığında, dosya yüklemesi hata verdiğinde veya parametre eksik geldiğinde de güvenli davranmalıdır.
* **Olası Etkiler:** Bilgi sızıntısı, fail open authorization, transaction tutarsızlığı veya Denial of Service (DoS).

---

## 2. Kök Nedenler
Uygulama beklenmeyen bir durumla karşılaştığında güvenli, tutarlı ve izlenebilir kalmalıdır. Mishandling şu durumlarda oluşur:
1. Exception yakalanmaz ve uygulama bilinmeyen bir state'e geçer
2. Hata kullanıcıya ham **stack trace** veya bağlantı bilgisi olarak döner
3. Yetki kontrol servisi hata verdiğinde işlem izinli sayılır (**fail open**)
4. **Transaction** yarıda kalır ve **rollback** yapılmaz
5. **Resource cleanup** yapılmaz ve kaynak tükenmesi (**DoS**) oluşur
6. Eksik parametre durumunda güvensiz varsayılan değer kullanılır
7. Error rate artışı loglanmaz veya alert üretmez

---

## 3. Tipik Senaryolar ve Kod Örnekleri

### A. Failing Open vs. Fail Closed
* **Savunmasız (Fail Open):** Policy servisi hata verdiğinde `True` dönerek yetkisiz erişime izin veriyor:
  ```python
  def can_access(user, resource):
      try:
          return policy_service.check(user.id, resource.id)
      except Exception:
          return True
  ```
* **Savunmalı (Fail Closed):** Hata durumunda olayı güvenlik loguna yazıp erişimi reddediyor (`False`):
  ```python
  def can_access(user, resource):
      try:
          return policy_service.check(user.id, resource.id)
      except Exception:
          log_security_event("policy_check_failed", user.id, resource.id)
          return False
  ```

### B. Verbose Error Disclosure (Detaylı Hata Sızıntısı)
* **Savunmasız response:**
  ```http
  HTTP/1.1 500 Internal Server Error
  Content-Type: text/plain

  DatabaseError: password authentication failed for user "billing_admin"
  Connection string: postgresql://billing_admin:secret@10.0.3.20/billing
  ```
* **Savunmalı response:** Detaylı hata sunucu tarafında güvenli loglanır; kullanıcıya yalnızca genel mesaj ve korelasyon için `request_id` dönülür:
  ```http
  HTTP/1.1 500 Internal Server Error
  Content-Type: application/json

  {
    "error": "request_failed",
    "request_id": "req_91ab"
  }
  ```

### C. Transaction ve State Tutarsızlığı
Örnek finansal akış:
1. Kaynak hesaptan para düş
2. Hedef hesaba para ekle
3. İşlem kaydını oluştur

*2. adım başarısız olduğunda 1. adım **rollback** edilmezse sistem tutarsız duruma düşer. Saldırgan network kesintisi, timeout veya paralel isteklerle (*race condition*) bu abnormal state'i bilinçli olarak tetikleyebilir.*

---

## 4. Savunma Kontrolleri
* **Fail Closed Varsayılanı:** Kritik akışlarda hata durumunda erişimi veya işlemi reddet.
* **Centralized Exception Handling:** Tüm hataları merkezi bir katmanda yakala ve yönet.
* **Genel Kullanıcı Mesajı + Request ID:** Kullanıcıya iç detay sızdırma; detaylı hatayı sunucuda güvenli logla.
* **Transaction & Rollback:** Transaction sınırlarını ve rollback davranışını açıkça tanımla.
* **Resource Cleanup:** Dosya, bağlantı ve bellek temizliği için `finally` / `defer` mekanizmalarını kullan.
* **Kaynak Koruması:** Rate limit, quota ve timeout değerleriyle *resource exhaustion* riskini azalt.
* **Hata İzleme:** Ani **error spike** ve tekrarlayan exception durumlarında alert üret.

> **Özet Kural:** A10, *"Hata olduğunda ne olur?"* sorusunu doğrudan bir güvenlik sorusuna dönüştürür. Güvenli sistem yalnızca mutlu yolda değil, hata anında da doğru davranmalıdır.
