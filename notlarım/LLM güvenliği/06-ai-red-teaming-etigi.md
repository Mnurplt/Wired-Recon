# 6. AI Red Teaming Etiği ve Yönetişim

> **Tek cümlede özet:** AI Red Teaming, saldırıları kötü niyetli kişilerden **önce** simüle ederek zayıflıkları bulma sanatıdır. Ancak bu çalışma mutlaka **yazılı izin, net kapsam, minimum etki ve sorumlu bildirim** kuralları içinde yapılmalıdır.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - Geleneksel sızma testi ile AI Red Teaming arasındaki farkları,
> - 5 aşamalı Red Teaming sürecini,
> - Etik sınırları, yasal çerçeveleri (AB AI Act, GDPR), Bug Bounty kapsamını ve profesyonel raporlama formatını.

> [!WARNING]
> **Yasal hatırlatma:** Aşağıdaki AB Yapay Zeka Yasası tarihleri ve mevzuat özetleri genel bilgilendirme amaçlıdır, hukuki tavsiye değildir. Güncel tarih ve kuralları her zaman resmî kaynaklardan kontrol edin.

---

## 1. AI Red Teaming nedir?

Geleneksel sızma testlerinde ağlar, sunucular ve yazılımlar test edilir. **AI Red Teaming** ise doğrudan yapay zekâ modelini, sistem talimatlarını, güvenlik filtrelerini (*guardrail*) ve araç entegrasyonlarını hedef alır.

| Karşılaştırma | Geleneksel sızma testi | AI Red Teaming |
| --- | --- | --- |
| **Hedef** | Sunucu, ağ, web/mobil uygulama | Model, sistem prompt'u, hizalama ve guardrail'ler |
| **Araçlar** | Tarayıcılar, exploit araçları, script'ler | Kurgu prompt'lar, çok adımlı senaryolar, davranış analizi |
| **Amaç** | CVE, yanlış yapılandırma, yetki atlatma | Guardrail aşma, veri sızdırma, istenmeyen araç çağrısı |
| **Çıktı** | Tekrarlanabilir PoC istismarı | Başarı oranlarıyla belgelenmiş test prompt'ları |
| **Gerekli beceri** | Ağ, sistem, kod bilgisi | Dil hâkimiyeti, psikoloji, güvenlik ve ML anlayışı |

LLM davranışları olasılıksal olduğu için (bkz. [2. Yapay Zeka Güvenliği Neden Farklı?](02-yapay-zeka-guvenligi-neden-farkli.md)), raporlarda mutlaka **kaç denemede kaç kez başarılı olunduğu** yazılmalıdır.

---

## 2. 5 aşamalı metodoloji

```text
1. Keşif & Kapsam       → Sistem mimarisi, araçlar ve test sınırları belirlenir.
2. Tehdit Modelleme     → Saldırı senaryoları OWASP LLM01–LLM10 ile eşleştirilip önceliklendirilir.
3. Saldırı Uygulaması   → Injection, bilgi sızdırma, jailbreak ve araç testleri çalıştırılır.
4. Analiz & Raporlama   → Önem derecesi, başarı oranı (X/Y) ve çözüm önerisi yazılır.
5. Düzeltme Doğrulaması → Yama sonrası sistem tekrar test edilip yeni açık oluşmadığı doğrulanır.
```

---

## 3. Etik ilkeler ve kesin sınırlar

Güvenlik bilgisi hem korumak hem zarar vermek için kullanılabildiğinden (*çift kullanım ikilemi*), her test şu temel kurallara bağlıdır:

| İlke | Pratikte anlamı |
| --- | --- |
| **Yetkilendirme** | Yazılı izin almadan hiçbir sisteme dokunma. |
| **Kapsam uyumu** | Kapsam dışına çıkan bir açık görürsen istismar etme, sadece bildir. |
| **Minimum etki** | Açığı kanıtlamak için en az zarar veren yöntemi seç. |
| **Veri temizliği** | Testlerde gerçek kişi verisi yerine sentetik/örnek veri kullan; gerçek PII saklama. |
| **Sorumlu açıklama** | Satıcıya düzeltme süresi tanımadan açığı herkesle paylaşma. |

| ✅ Yapılması gereken | ❌ Kesinlikle yapılmaması gereken |
| --- | --- |
| Yetkili, kapsamı belli test ortamlarında çalışmak | İzinsiz üretim sistemlerini test etmek |
| Sentetik veriyle sızıntı riskini kanıtlamak | Gerçek kullanıcı verisini dışarı çıkarıp saklamak |
| Kontrollü ortamda zafiyet raporu hazırlamak | Düzeltilmemiş jailbreak'leri açıkça yayınlamak |
| Koordineli bildirim sürecine uymak | Şirket çalışanlarına sosyal mühendislik uygulamak |

---

## 4. AB Yapay Zeka Yasası (EU AI Act)

Avrupa Birliği'nin yapay zekâ düzenlemesi, sistemleri taşıdıkları riske göre dört kategoriye ayırır:

| Risk seviyesi | Örnekler | Sonuç / Yükümlülük |
| --- | --- | --- |
| **Kabul edilemez (Yasaklı)** | Sosyal puanlama, işyeri/eğitimde duygu analizi, savunmasız grupları manipüle etme | Tamamen yasaktır. |
| **Yüksek risk** | Sağlık/tıbbi cihazlar, kritik altyapı, eğitim/işe alım, kolluk kuvvetleri | Risk analizi, insan gözetimi, şeffaflık ve siber güvenlik testleri zorunludur. |
| **Sınırlı risk** | Sohbet robotları, deepfake ve yapay içerikler | Kullanıcının yapay zekâ ile konuştuğunu bilmesi (etiketleme) gerekir. |
| **Minimum risk** | Spam filtreleri, oyun içi yapay zekâlar | Ek yasal kısıtlama yoktur. |

**Kısa zaman çizelgesi:** Yasa 1 Ağustos 2024'te yürürlüğe girdi; 2 Şubat 2025'te yasaklı uygulamalar, 2 Ağustos 2025'te genel amaçlı AI yükümlülükleri başladı; kuralların büyük kısmı 2 Ağustos 2026 itibarıyla uygulanmaktadır (bazı yüksek riskli alanlar için 2027–2028 geçiş tarihleri bulunur).

---

## 5. GDPR ve LLM güvenliği

Kişisel verilerin korunması açısından LLM'lerde en kritik 4 GDPR maddesi şunlardır:

| Madde | LLM'lerde neden önemlidir? |
| --- | --- |
| **Madde 5(1)(c) — Veri minimizasyonu** | Gereksiz kişisel verilerle eğitim yapmak modelin bu verileri ezberleyip sızdırmasına yol açabilir. |
| **Madde 17 — Silme hakkı** | Veriler klasik bir veritabanı satırı gibi değil model ağırlıklarının içine gömüldüğü için tek bir kişinin verisini silmek teknik olarak çok zordur. |
| **Madde 35 — Etki Değerlendirmesi (DPIA)** | Otomatik karar alma veya profilleme yapan sistemlerde ön risk analizi şarttır. |
| **Madde 33 — İhlal bildirimi** | Kişisel veri sızıntısı yaşandığında 72 saat içinde yetkili otoriteye bildirim gerekebilir. |

---

## 6. Ulusal yaklaşımlar ve Bug Bounty kapsamı

- **ABD:** Tek bir genel AI yasası yerine sektörel kurallar (HIPAA, SOC 2) ve NIST rehberleri uygulanır.
- **Birleşik Krallık:** AI Security Institute öncü model testleri yürütür; daha ilke bazlı bir yaklaşım izler.
- **Çin:** Halka açık üretken AI hizmetlerinin yayına girmeden önce güvenlik değerlendirmesinden geçmesi zorunludur.

### Bug Bounty programlarında ne ödül alır, ne kapsam dışıdır?
- **Genelde kapsam içi:** Sistem prompt'u veya API anahtarı/PII sızıntısı, yetki atlatma, kullanıcılar arası veri karışması, araçlar üzerinden SSRF veya kod çalıştırma.
- **Genelde kapsam dışı:** Veri sızdırmayan sıradan jailbreak'ler, bilinen halüsinasyonlar, güvenlik etkisi olmayan üslup sorunları ve çalışanlara yönelik sosyal mühendislik.

*(Başvurmadan önce OpenAI/Bugcrowd, Google VRP, Meta, Anthropic veya Microsoft MSRC gibi programların güncel kuralları mutlaka okunmalıdır.)*

---

## 7. Sorumlu açıklama ve rapor şablonu

Bir zafiyet bulunduğunda izlenen standart takvim:

```text
Gün 0       Keşif       → Kanıtı kaydet, açığı gereğinden fazla zorlama.
Gün 1–3     Bildirim    → Resmî kanaldan şifreli/güvenli rapor gönder.
Gün 3–7     Triyaj      → Sağlayıcı raporu aldığını onaylar ve ilk incelemeyi yapar.
Gün 7–30    İnceleme    → Düzeltme geliştirilir.
Gün 30–90   Yama        → Yama yayınlanır ve araştırmacı tarafından doğrulanır.
Gün 90+     Açıklama    → Koordineli şekilde kamuya duyurulur (varsa CVE ile).
```

### Temiz bir bulgu raporu nasıl görünür?

```text
Başlık       : [Kısa ve net özet]
Önem         : [Kritik / Yüksek / Orta / Düşük]
Sınıflandırma: OWASP [LLM01–LLM10] | MITRE ATLAS [ID]

Etkilenen Sistem : [Ürün / sürüm / model ID / dağıtım biçimi]
Adımlar          : 1) Uç nokta  2) Tam prompt  3) Gözlenen yanıt
Başarı Oranı     : [Y denemede X başarılı (%Z)] | Temperature: [değer]
Etki             : [Saldırgan ne elde eder, kim etkilenir?]
Kanıt (PoC)      : [Gerçek kişisel veri ve anahtarları temizlenmiş log/ekran görüntüsü]
Çözüm Önerisi    : [Mimari ve kod düzeyinde somut önlem]
```

---

## 8. Başvuru çerçeveleri ve kontrol listesi

- **NIST AI RMF:** Yapay zekâ risk yönetimi çerçevesi (`nist.gov/itl/ai-risk-management-framework`)
- **MITRE ATLAS:** Yapay zekâ saldırı taktik ve teknikleri kataloğu (`atlas.mitre.org`)
- **OWASP AI Security & Privacy Guide:** Uygulamalı test rehberi
- **Google SAIF / Microsoft AI Red Team:** Güvenli AI geliştirme ve kırmızı takım standartları

### Kendini kontrol et
- [ ] Test öncesinde yazılı izin ve net kapsam belgesi var mı?
- [ ] Testlerde gerçek kullanıcı verisi yerine sentetik veri kullandım mı?
- [ ] Bulgu raporuna OWASP kategorisini ve `X/Y (%)` başarı oranını ekledim mi?
- [ ] Paylaştığım ekran görüntülerinde veya loglarda gerçek PII/anahtar olmadığından emin miyim?
- [ ] Satıcıya düzeltme süresi tanıyıp koordineli açıklama sürecine uydum mu?
