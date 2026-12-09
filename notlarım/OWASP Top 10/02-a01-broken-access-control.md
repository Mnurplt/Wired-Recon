# 02 — A01:2025 Broken Access Control

## 1. Tanım ve Önemi
* **OWASP Top 10:2025'te 1. sıradadır.**
* **Tanım:** Kullanıcıların kendilerine tanımlanan izinlerin dışındaki veri veya işlevlere erişebilmesidir.
* **Temel Prensip:** Bir kullanıcının sisteme giriş yapmış olması (**Authentication**), her kaynağa erişebileceği (**Authorization**) anlamına gelmez. Yetki kararı mutlaka **sunucu tarafında (server-side)** doğrulanmalıdır.
* **Tipik Örnekler:**
  * Başka bir kullanıcının faturasını/siparişini görüntülemek (**IDOR**)
  * Standart kullanıcıyla admin endpoint'ine istek atmak (yetki yükseltme)
  * `tenant_id` değiştirerek başka bir müşterinin verisine erişmek
  * **SSRF (Server-Side Request Forgery):** 2025 sürümünde A01 kapsamına alınmıştır; çünkü saldırganın doğrudan erişememesi gereken iç ağ kaynaklarına sunucu üzerinden erişim sağlamasına yol açar.

---

## 2. Kök Nedenler
Access control hataları çoğunlukla şu tasarım/uygulama eksikliklerinden doğar:
1. **Authentication var, Authorization yok:** Endpoint sadece login kontrolü yapar, yetki kontrolü yapmaz.
2. **Sahiplik (Ownership) kontrolü eksikliği:** Kullanıcıya ait olmayan `id`, `account_id`, `tenant_id`, `file_id` değerlerinin doğrudan kabul edilmesi.
3. **UI'da gizleme yanılgısı:** Admin işlevlerinin sadece arayüzde (frontend) saklanması.
4. **HTTP method tutarsızlığı:** Aynı endpoint'te farklı HTTP methodlarının farklı yetki kontrollerine sahip olması.
5. **Client verisine güvenme:** JWT, cookie, hidden field veya request header içindeki rol bilgisinin doğrulanmadan kabul edilmesi.
6. **Tenant Isolation eksikliği:** Multi-tenant uygulamalarda müşteri verilerinin birbirinden izole edilmemesi.

---

## 3. Tipik Saldırı Senaryosu (IDOR)
1. **Normal İstek:** `user_a` kendi siparişini görüntüler:
   ```http
   GET /api/orders/1001 HTTP/1.1
   Host: vulnerable-app.example
   Cookie: session=user_a_session
   ```
2. **Saldırı İsteği:** Saldırgan sadece sipariş ID'sini değiştirir:
   ```http
   GET /api/orders/1002 HTTP/1.1
   Host: vulnerable-app.example
   Cookie: session=user_a_session
   ```
3. **Sonuç:** Uygulama `1002` numaralı siparişin `user_a`'ya ait olup olmadığını kontrol etmeden veriyi dönerse **IDOR (Insecure Direct Object Reference)** zafiyeti oluşur.

---

## 4. Savunmasız vs. Savunmalı Kod

### Savunmasız Kod
Sadece `order_id` ile sorgu atılıyor; oturumdaki kullanıcı ile kayıt sahibi eşleştirilmiyor:
```python
@app.get("/api/orders/<order_id>")
def get_order(order_id):
    order = db.query("SELECT * FROM orders WHERE id = ?", [order_id])
    return jsonify(order)
```

### Savunmalı Kod
Kayıt hem `order_id` hem de oturumdaki kullanıcının kimliği (`owner_id`) ile filtreleniyor; admin gibi özel roller merkezi policy ile tanımlanıyor:
```python
@app.get("/api/orders/<order_id>")
def get_order(order_id):
    user = current_user()
    order = db.query(
        "SELECT * FROM orders WHERE id = ? AND owner_id = ?",
        [order_id, user.id]
    )
    if not order:
        abort(404)
    return jsonify(order)
```

---

## 5. Test Yaklaşımı
Access control testi tek kullanıcıyla yapılamaz. En az **iki farklı yetki seviyesinde** hesapla çapraz karşılaştırma yapılmalıdır:
* **Test Edilecek Roller:**
  1. Anonim kullanıcı (oturumsuz)
  2. Standart kullanıcı (Kullanıcı A)
  3. Farklı standart kullanıcı (Kullanıcı B — yatay yetki testi / IDOR için)
  4. Yetkili kullanıcı
  5. Admin veya Tenant Owner
* **Kritik Kural:** Aynı endpoint üzerinde **tüm HTTP methodları (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) ayrı ayrı** test edilmelidir. *(Örn. `GET` korunuyor ama `DELETE` unutulmuş olabilir.)*

---

## 6. Savunma Kontrolleri
* **Deny-by-Default:** Varsayılan olarak tüm erişimleri reddet, yalnızca açıkça izin verilenlere yol ver.
* **Merkezi Authorization:** Yetki kararlarını her endpoint'te dağınık yazmak yerine merkezi middleware veya policy katmanında uygula.
* **Zorunlu Ownership Kontrolü:** Kaynak sahipliği kontrolünü domain model içinde zorunlu kıl.
* **Tenant Isolation:** Multi-tenant kontrollerini doğrudan veritabanı sorgularına ve servis katmanına yerleştir.
* **Client'a Güvenme:** İstemciden gelen rol, fiyat, limit veya `owner` bilgilerini asla doğrudan güvenilir kabul etme.
* **Sıkı CORS Politikası:** CORS ayarlarını yalnızca güvenilir origin'lerle sınırla.
* **Loglama ve Alarm:** Yetki hatası (access control failure) olaylarını logla, tekrarlı denemelerde alert üret.

---

## 7. Raporlama İpucu
İyi bir A01 bulgusu sadece *"başka kullanıcının verisi görülüyor"* demez; şunları net biçimde içerir:
* Hangi **rol** ile hangi **kaynağa** erişildiği
* **Beklenen davranış** vs. **gerçekleşen yanıt (actual response)**
* Etkilenen **veri tipi**
* Önerilen **server-side ownership** çözümü
