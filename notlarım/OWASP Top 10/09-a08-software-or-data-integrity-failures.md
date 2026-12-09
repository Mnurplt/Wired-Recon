# 09 — A08:2025 Software or Data Integrity Failures

## 1. Tanım ve Önemi
* **Tanım:** Kodun, güncellemelerin, serialized verinin veya kritik verinin **bütünlüğü (integrity)** doğrulanmadan güvenilir kabul edilmesidir.
* **A03 (Supply Chain) ile Farkı:** Daha alt seviyedeki trust boundary ve bütünlük doğrulama hatalarına odaklanır. Merkezdeki soru şudur: **"Bu veri veya yazılım parçası beklenen kaynaktan mı geldi ve değiştirilmediği doğrulandı mı?"**
* **Risk Alanları:** Client-side state, serialized object, update paketi, CDN script'i, plugin, cookie veya build artifact'ları imza/hash/server-side lookup olmadan kabul edildiğinde saldırgan veri manipülasyonuyla sistemin güven kararlarını değiştirebilir.

---

## 2. Kök Neden: Doğrulanmayan Güven Varsayımları
Güvenlikte güven (*trust*), doğrulama olmadan varsayılmaz. A08 çoğunlukla şu hatalı varsayımlardan doğar:
* *"Bu update güvenilir kaynaktan geliyordur."*
* *"Bu serialized object kullanıcı tarafından değiştirilemez."*
* *"Bu CDN script'i her zaman aynı içeriktedir."*
* *"Bu cookie client tarafında değişse bile önemli değildir."*
* *"Bu artifact doğru build'den gelmiştir."*

---

## 3. Tipik Saldırı Senaryoları

### A. Insecure Deserialization
Uygulama kullanıcıdan gelen serialized veriyi imza veya bütünlük kontrolü olmadan işlerse saldırgan object graph'i manipüle edebilir:
```http
POST /cart/restore HTTP/1.1
Host: vulnerable-app.example
Content-Type: application/json

{
  "state": "rO0ABXNyABFjb20uZXhhbXBsZS5DYXJ0..."
}
```
* **Etki:** Yetkisiz state değişimi, privilege escalation veya bazı platformlarda **Remote Code Execution (RCE)**.

### B. Client-Side State Manipülasyonu
* **Savunmasız cookie:**
  ```http
  Cookie: user={"id":42,"role":"user","discount":10}
  ```
* **Saldırganın değiştirdiği cookie:**
  ```http
  Cookie: user={"id":42,"role":"admin","discount":90}
  ```
* **Güvenli yaklaşım:** Kritik state mümkünse **sunucu tarafında** tutulmalıdır. Client'a yalnızca rastgele ve anlamsız bir oturum kimliği (**opaque token**) verilir; sunucu `role` veya `discount` bilgisini kendi veritabanından okur:
  ```http
  Set-Cookie: session=opaque_random_id; HttpOnly; Secure; SameSite=Lax
  ```

### C. Third-Party (CDN) Script Riski
Harici bir script ele geçirildiğinde (*compromise*), o script'i yükleyen tüm kullanıcı oturumları tehlikeye girer. Kritik sayfalarda 3. parti script kullanımı sınırlandırılmalı, **SRI (Subresource Integrity)** ve **CSP (Content Security Policy)** kullanılmalıdır:
```html
<script src="https://cdn.example/library.min.js"
        integrity="sha384-EXAMPLE_HASH"
        crossorigin="anonymous">
</script>
```

---

## 4. Savunma Kontrolleri
* **Dijital İmza & Bütünlük Kontrolü:** Yazılım paketlerini, auto-update mekanizmalarını ve veri artifact'larını dijital imza veya hash ile doğrula.
* **Unsigned Serialized Data Reddi:** Trust boundary dışından gelen imzasız serialized veriyi asla kabul etme.
* **Server-Side State:** Kritik state'i client tarafında tutma; zorunluysa imzala ve kapsamını dar tut.
* **CI/CD Bütünlüğü:** Pipeline ve artifact promotion akışını bütünlük kontrolleriyle koru.
* **3. Parti Script Sınırlaması:** Harici script sayısını azalt, **SRI** ve **CSP** uygula.
* **Token Doğrulaması:** Cookie, JWT ve token içeriklerinde `scope`, `expiry` ve `signature` kontrollerini zorunlu kıl.

> **Özet Kural:** A08'in temel sorusu nettir: **"Bu veri nereden geldi ve yolda değiştirilmediğini nereden biliyoruz?"**
