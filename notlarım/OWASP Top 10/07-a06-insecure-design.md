# 07 — A06:2025 Insecure Design

## 1. Tanım ve Önemi
* **Tanım:** Güvenlik kontrolünün tasarım aşamasında hiç düşünülmemesi veya yanlış tasarlanmasıdır.
* **Temel Ayrım:** Implementation bug (kodlama hatası) ile tasarım hatası birbirinden farklıdır. **Güvensiz bir tasarım, kusursuz kodlansa bile güvensiz bir akış üretir.**
* **Odak Alanları:** İş mantığı (*business logic*), finansal işlemler, çok kiracılı mimari, kullanıcı rolleri, rate limit, abuse prevention ve state transition (durum geçişleri).
* **Örnek:** Parametreli sorgu ve doğru authentication olsa bile; sistem tasarım gereği indirim kuponunun sınırsız kullanımını, fiyatın client'tan gönderilmesini veya adımların atlanmasını engellemiyorsa problem **tasarım** seviyesindedir.

---

## 2. Kök Nedenler
Insecure Design genellikle şu eksikliklerden doğar:
1. **Threat modeling** (tehdit modelleme) yapılmaması
2. **Abuse case / misuse case** senaryolarının yazılmaması
3. İş mantığı limitlerinin tanımlanmaması
4. Güvenlik gereksinimlerinin **user story** içine dahil edilmemesi
5. Kritik işlemlerde **state machine**'in açıkça tasarlanmaması
6. Multi-tenant, ödeme, iade, kupon ve rezervasyon akışlarının yalnızca **mutlu yol (happy path)** üzerinden düşünülmesi

---

## 3. Implementation Bug vs. Tasarım Hatası

| Özellik | Implementation Bug (Örn. A01) | Tasarım Hatası (A06) |
| :--- | :--- | :--- |
| **Gereksinim** | Her kullanıcı yalnızca kendi faturasını görebilir. | Kampanya kodu kullanıcı başına sınırsız kullanılabilir. |
| **Hata / Sonuç** | Endpoint `owner_id` kontrolünü unutmuş. | Kullanıcı aynı kuponu binlerce kez kullanıp finansal zarar oluşturuyor. |
| **Kök Neden** | Doğru gereksinim var, kodda uygulanmamış. | Güvenlik kontrolü tasarım aşamasında hiç oluşturulmamış. |

---

## 4. İş Mantığı Saldırısı Örneği (Checkout Manipülasyonu)
Güvensiz ödeme akışı:
1. Sepet toplamını client hesaplar.
2. Backend client'tan gelen `total_amount` değerini doğrudan kabul eder.
3. Ödeme sağlayıcısına bu tutar gönderilir ve sipariş onaylanır.

Saldırganın manipüle ettiği istek:
```http
POST /checkout HTTP/1.1
Host: vulnerable-app.example
Content-Type: application/json

{
  "cart_id": "cart_8841",
  "total_amount": 1.00,
  "currency": "USD"
}
```
> **Neden A06?** Backend sepet toplamını ürün kataloğundan yeniden hesaplamıyorsa kod "hatasız" çalışıyor görünse bile güvenlik kontrolü yanlış trust boundary'ye (client tarafına) bırakılmıştır.

---

## 5. Güvenli Tasarım İçin Sorulması Gereken 7 Soru
1. Bu akışı kim, nasıl kötüye kullanabilir?
2. Kullanıcı hangi değerleri manipüle edebilir?
3. Hangi kararlar client tarafına bırakılmış?
4. Hangi **state geçişleri** yasak olmalı?
5. İşlem yarıda kesilirse sistem nasıl davranmalı?
6. **Rate limit** ve **abuse detection** nerede uygulanmalı?
7. Tenant, rol ve sahiplik sınırları nerede kontrol edilmeli?

---

## 6. Mini Threat Modeling Şablonu
* **Varlık:** Payment transaction
* **Saldırgan:** Standart kullanıcı
* **Hedef:** Ürünleri gerçek tutardan düşük fiyata almak
* **Trust Boundary:** Browser -> Backend API
* **Tehdit:** Client `total_amount` manipülasyonu
* **Kontrol:** Backend sepet toplamını kendi ürün kataloğundan tekrar hesaplar
* **Test:** İstek içindeki `total_amount` değiştirilir, backend manipüle edilmiş tutarı reddeder

---

## 7. Savunma Kontrolleri
* Güvenlik gereksinimlerini **tasarım aşamasında** dokümante et.
* Kritik akışlar için **threat modeling**'i zorunlu hale getir.
* **Abuse case**'leri user story'lere ekle.
* Client tarafından gelen iş açısından kritik (*business-critical*) değerlere asla güvenme.
* **State machine** ve izin verilen geçiş kurallarını (*allowed transitions*) açıkça tanımla.
* Unit ve integration testleri **misuse case**'leri de kapsayacak şekilde yaz.
* **Secure design pattern** ve **paved road** (güvenli hazır bileşen) yaklaşımını benimse.

> **Test Notu:** Insecure Design bulguları otomatik tarayıcılarla (scanner) kolayca bulunamaz; test uzmanının iş mantığını, rol modelini ve sistemin beklenen güvenli davranışını derinlemesine anlamasını gerektirir.
