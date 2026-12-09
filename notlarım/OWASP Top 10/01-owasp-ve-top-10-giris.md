# 01 — OWASP ve OWASP Top 10 (2025) Giriş

## 1. OWASP Top 10 Nedir? (ve Ne Değildir?)
* **Nedir?** Web uygulamalarındaki en kritik güvenlik risklerini anlamak için kullanılan en yaygın farkındalık referansıdır. Geliştiriciler, güvenlik ekipleri ve yöneticiler arasında **ortak bir risk dili** oluşturur.
* **Ne değildir?** Tek başına bir test metodolojisi, yasal uyumluluk standardı veya eksiksiz bir güvenlik kontrol listesi (checklist) **değildir**.
* **Amacı:** Sadece zafiyet adlarını ezberletmek değil; zafiyetin **kök nedenini (root cause)** anlamak, riskleri önceliklendirmek ve güvenli tasarım–geliştirme–test–operasyon–incident response süreçleri arasında bağ kurmaktır.

---

## 2. OWASP Ekosistemi
**OWASP (Open Worldwide Application Security Project):** Yazılım güvenliğini görünür, anlaşılır ve uygulanabilir hale getirmeyi amaçlayan açık ve topluluk temelli bir ekosistemdir.

> **İsim Değişikliği Notu:** Eskiden *Open **Web** Application Security Project* olarak bilinirdi. Zamanla API, mobil, software supply chain, cloud-native ve LLM güvenliğini de kapsadığı için resmi adı **Open Worldwide Application Security Project** olmuştur. Buna rağmen **OWASP Top 10** hâlâ doğrudan web uygulama güvenliğine odaklanır.

### Öne Çıkan OWASP Standart ve Rehberleri
| Proje | Ne İşe Yarar? |
| :--- | :--- |
| **OWASP ASVS** | Modern web uygulamaları ve servisleri için doğrulanabilir güvenlik gereksinimleri sunar. |
| **OWASP SAMM** | Kurumların yazılım güvenliği olgunluğunu ölçmeye yardımcı olur. |
| **OWASP Cheat Sheet Series** | Geliştiriciler ve savunucular için uygulanabilir güvenli kodlama rehberleri sağlar. |

### Öne Çıkan Açık Kaynak OWASP Araçları
* **OWASP ZAP:** Proxy tabanlı dinamik güvenlik testi (DAST).
* **OWASP Dependency-Check:** Projelerdeki bilinen zafiyetli bileşenleri tespit eder.
* **OWASP Amass:** Attack surface (saldırı yüzeyi) ve asset discovery (varlık keşfi).
* **OWASP WebGoat & Juice Shop:** Eğitim amaçlı, kasıtlı olarak zafiyetli hazırlanmış pratik uygulamaları.
* **OWASP CycloneDX:** SBOM (*Software Bill of Materials*) ve tedarik zinciri görünürlüğü standardı/araçları.

---

## 3. OWASP Top 10'un Kısa Geçmişi
* **Başlangıç:** 2003 yılında pratik bir başlangıç noktası sunmak için ortaya çıktı.
* **Güncel Sürüm:** **OWASP Top 10:2025** (önceki sürümler: 2021, 2017).
* **Nasıl Hazırlanır?** Sabit bir takvime bağlı değildir. Sadece "en sık görülen" zafiyetler sayılmaz; topluluk verileri, **CVE/CWE eşlemeleri**, *exploitability* (istismar edilebilirlik), *impact* (etki) değerlendirmeleri ve sahadaki güncel riskler birlikte ele alınır.

---

## 4. OWASP Top 10:2025 Listesi
Her kategori tek bir zafiyeti değil, **benzer kök nedenlere sahip zafiyet ailelerini** temsil eder (örneğin *Injection*; SQLi, OS Command Injection, NoSQLi, LDAP Injection ve XSS'i kapsar).

| Kod | Kategori | Kısa Anlamı |
| :--- | :--- | :--- |
| **A01** | **Broken Access Control** | Kullanıcının yetkisi dışındaki veri veya işlevlere erişebilmesi (IDOR, yetki yükseltme, CORS, SSRF vb.) |
| **A02** | **Security Misconfiguration** | Uygulama, framework, cloud, sunucu veya güvenlik başlıklarının yanlış yapılandırılması |
| **A03** | **Software Supply Chain Failures** | Dependency, build, artifact, CI/CD veya dağıtım zincirindeki güven sorunları |
| **A04** | **Cryptographic Failures** | Hassas verinin zayıf, eksik veya yanlış kriptografi ile korunması |
| **A05** | **Injection** | Güvenilmeyen girdinin interpreter tarafından komut veya sorgu olarak çalıştırılması |
| **A06** | **Insecure Design** | Güvenlik kontrolünün tasarım aşamasında hiç oluşturulmaması veya yanlış tasarlanması |
| **A07** | **Authentication Failures** | Kimlik doğrulama, parola kurtarma, MFA veya oturum (session) yönetimi hataları |
| **A08** | **Software or Data Integrity Failures** | Kod, güncelleme, serialized data veya kritik veri bütünlüğünün doğrulanmaması |
| **A09** | **Security Logging and Alerting Failures** | Güvenlik olaylarının loglanmaması, izlenmemesi veya aksiyona dönüşmemesi |
| **A10** | **Mishandling of Exceptional Conditions** | Hata, abnormal state, fail open ve exception yönetimi kusurları |

---

## 5. 2025 Sürümünde Öne Çıkan Değişiklikler
2025 sürümü daha belirgin bir **kök neden (root cause)** yaklaşımı benimser (2 yeni/genişletilmiş kategori + 1 konsolidasyon):
1. **A03 Genişledi (*Software Supply Chain Failures*):** Eski *"Vulnerable and Outdated Components"* kapsamı genişletilerek build pipeline, artifact repository, package registry ve dağıtım altyapısı da dahil edildi.
2. **A10 Yeni Kategori (*Mishandling of Exceptional Conditions*):** Hatalı exception yönetimi, *fail open*, mantık hataları ve abnormal state yönetimi ayrı bir başlık oldu.
3. **SSRF Konsolidasyonu:** 2021'de ayrı bir kategori olan **SSRF**, artık **A01:2025 Broken Access Control** altında yer alıyor.
4. **A09 Vurgusu (*Logging and Alerting*):** Sadece log tutmak değil, **aksiyona dönüşebilir uyarı (alerting)** ve *incident response* bağlantısı öne çıkarıldı.

---

## 6. Kaliteli Bir Güvenlik Bulgusu Neleri İçermelidir?
Bir testte yalnızca *"payload çalıştı mı?"* sorusu yetersizdir. Güçlü bir bulgu şu 6 kanıtla desteklenir:
1. Etkilenen **endpoint** ve **HTTP method**
2. **Yetki seviyesi** ve saldırgan ön koşulu
3. **Başarılı ve başarısız request** karşılaştırması
4. **Veri etkisi** (okuma, değiştirme, silme, finansal işlem, hesap ele geçirme)
5. **Savunma eksikliğinin nedeni** (kontrol yokluğu, yanlış kontrol yeri, yanlış trust boundary)
6. **Tekrarlanabilirlik** ve **iş etkisi** (business impact)

---

## 7. Temel Güvenlik Kavramları
* **Trust Boundary (Güven Sınırı):** Güvenilen ve güvenilmeyen alanları ayıran mantıksal sınırdır (tarayıcı, mobil uygulama, reverse proxy, backend, veritabanı, 3. parti servisler arası).
* **Server-Side Enforcement:** Güvenlik kararının saldırganın değiştiremeyeceği sunucu tarafında verilmesidir. *Frontend'de buton gizlemek veya JS kontrolü yapmak güvenlik kontrolü değildir.*
* **Fail Closed:** Sistem hata aldığında en güvenli (kapalı/reddeden) varsayılan duruma geçmesidir. *(Örn. yetki servisi çöktüğünde işlemi onaylamak yerine reddetmek.)*
* **Positive Validation (Allowlist):** Tehlikeli karakterleri engellemeye çalışmak (blocklist) yerine, **beklenen geçerli formatın** açıkça tanımlanmasıdır.

---

## 8. Pratik Örnek: Kategoriler Nasıl Kesişir?
Saldırganın başka bir kullanıcıya ait siparişi istemesi:
```http
GET /api/orders/78391 HTTP/1.1
Host: vulnerable-app.example
Cookie: session=standard_user_session
```
Bu tek senaryoda birden fazla OWASP kategorisi devreye girebilir:
* **Birincil Risk → A01 (Broken Access Control):** Sunucu sadece `id` değerine bakıp kaydın oturumdaki kullanıcıya ait olduğunu doğrulamıyorsa.
* **İkincil Risk → A10 (Mishandling of Exceptional Conditions):** Endpoint hata durumunda kullanıcıya *stack trace* döndürüyorsa.
* **İkincil Risk → A09 (Security Logging and Alerting Failures):** Bu yetkisiz erişim denemesi loglanmıyor ve alarm üretmiyorsa.

> **Özet Kural:** OWASP kategorileri birbirinden tamamen izole değildir; bir bulgunun **birincil** bir kategorisi olurken aynı anda **ikincil** riskleri de açığa çıkarabilir.
