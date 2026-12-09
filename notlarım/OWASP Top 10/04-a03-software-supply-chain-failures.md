# 04 — A03:2025 Software Supply Chain Failures

## 1. Tanım ve Önemi
* **2025 Sürümünün En Büyük Genişlemesi:** Eski *"Vulnerable and Outdated Components"* başlığının ötesine geçerek yalnızca zafiyetli kütüphane kullanımını değil; **dependency, build sistemi, CI/CD pipeline, artifact repository, developer tooling ve dağıtım altyapısını** da kapsar.
* **Neden Kritik?** Modern web uygulamaları çoğu zaman kendi yazdığımız koddan çok daha fazla üçüncü taraf koda, pakete, container image'a ve build aracına dayanır.
* **Saldırı Yüzeyi:** Saldırganın hedefi her zaman production endpoint'i değildir; bir npm paketi, GitHub Action, CI runner, container registry, IDE extension veya vendor update mekanizması hedef alınabilir. Kötü amaçlı kod **güvenilen kanaldan** geldiği için klasik perimeter savunmalarını aşabilir.

---

## 2. Kök Neden: Tedarik Zinciri Bileşenleri
Bir uygulama binlerce doğrudan ve dolaylı (*transitive*) bağımlılık kullanabilir. Uygulama güvenliği şu 9 halkaya bağlıdır:
1. Package registry
2. Open-source library
3. Build tool
4. CI/CD runner
5. Container image
6. Artifact registry
7. IDE extension
8. Deployment script
9. Third-party SaaS entegrasyonu

*Bu zincirdeki herhangi bir halkanın zafiyetli kalması veya ele geçirilmesi tüm uygulamayı riske atar.*

---

## 3. Tipik Riskler
* Zafiyetli, eski veya bakımı durmuş (**unmaintained**) paket kullanımı
* **Transitive dependency** görünürlüğünün olmaması
* **Package confusion** (dependency confusion) veya **typosquatting**
* **CI/CD secret** sızıntısı
* Build artifact'larının **imzalanmaması**
* Developer workstation veya **IDE extension** üzerinden compromise
* **SBOM** envanterinin bulunmaması
* Vendor güncellemelerinin kontrolsüz biçimde tüm ortamlara yayılması

---

## 4. Savunmasız Dependency Saldırı Akışı
```text
Developer laptop
  -> npm install unknown-helper
  -> package runs postinstall script
  -> CI token is read from environment
  -> malicious package publishes modified build artifact
  -> production deploys compromised artifact
```
> **Kritik Ders:** Uygulama kodunda tek bir klasik SQL Injection bile olmayabilir; ancak üretime doğrudan kötü amaçlı kod girdiği için etki çok daha yıkıcı olur.

---

## 5. SBOM ve Dependency Kontrolü
* **SBOM (Software Bill of Materials):** Uygulamanın hangi bileşenlerden ve sürümlerden oluştuğunu gösteren envanterdir. Tek başına savunma değildir; ancak **vulnerability management, lisans kontrolü, incident response ve görünürlük** için zorunludur.
* **Örnek Tarama Komutları:**
  ```bash
  npm audit --production
  pip-audit
  osv-scanner --recursive .
  ```
* **Önemli Değerlendirme Kuralı:** Tarama çıktısı tek başına karar değildir. Bir CVE'nin gerçekten *exploitable* olup olmadığı; **kullanılan versiyon, çağrılan fonksiyon, exposed endpoint ve compensating control** ile birlikte değerlendirilmelidir.

---

## 6. Güvenli CI/CD Prensipleri
* **Branch protection** ve zorunlu code review uygula.
* CI/CD secret'larını **environment scope** ile sınırla.
* **Build** ve **deploy** yetkilerini birbirinden ayır.
* Artifact'ları her ortam için yeniden build etmek yerine **imzalı artifact'ı promote et**.
* **Package lock** dosyalarını da code review sürecine dahil et.
* Build log'larında **secret maskeleme** uygula.
* Dependency güncellemelerini **staged rollout** (kademeli dağıtım) ile yay.
* Container image'larını düzenli tara ve **minimal base image** kullan.

---

## 7. Test Yaklaşımı
Supply chain testi sadece `npm audit` çalıştırmak değildir; şu 8 alan incelenmelidir:
1. Dependency manifest ve lock dosyaları
2. Transitive dependency riski
3. Build pipeline yetki (permission) modeli
4. Artifact signing ve provenance (köken doğrulama)
5. Package/container registry kaynakları
6. Secret exposure (sızıntı) kontrolü
7. Release approval (yayın onay) süreci
8. Vendor update süreçleri

---

## 8. Savunma Kontrolleri
* **SBOM** üret ve merkezi olarak takip et.
* Güvenilir package registry ve sabitlenmiş sürüm (**pinned version**) kullan.
* Dependency güncelleme sürecini **risk bazlı** işlet.
* **CI/CD pipeline'ını production kadar kritik** kabul et.
* Build artifact'larını **imzala** ve deploy öncesi bütünlüğünü doğrula.
* **Developer tooling** ve workstation güvenliğini supply chain kapsamına al.

> **Özet Kural:** Web güvenliği artık yalnızca HTTP endpoint testi değildir. *"Uygulama nereden build ediliyor, üretime hangi kod gidiyor ve bütünlüğü nasıl doğrulanıyor?"* soruları da güvenlik testinin ayrılmaz parçasıdır.
