# 01 — Hata Ayıklamayı Hızlandıran Issue Template Tasarımı

## 1. İyi Bir Issue Template'in Amacı
* Geliştiriciye hatayı **yeniden üretme (reproduce)** ve **kök nedeni (root cause)** bulma aşamalarında büyük zaman kazandırır.
* Hata hakkındaki tüm bağlamı **tek seferde, yapılandırılmış ve okunabilir** biçimde aktararak ekip içi iletişimi netleştirir ve çözüm süresini ciddi ölçüde kısaltır.

---

## 2. İyi Bir Issue Template'in 5 Temel İlkesi
1. **Tekrarlanabilirlik (Reproducibility):** Adımlar net değilse debug süresi katlanır.
2. **Ortam Farkındalığı:** Sürüm, cihaz ve ortam bilgisi (`production` / `staging` / `local`) şarttır.
3. **Beklenen vs. Gerçekleşen Ayrımı:** Ne olması gerektiği ile gerçekte ne olduğu net biçimde ayrılmalıdır.
4. **Kanıtlar:** Ekran görüntüsü, API logları ve stack trace gibi somut veriler eklenmelidir.
5. **Düşük Sürtünme (Low Friction):** Kritik alanlar net olmalı, ek detaylar opsiyonel kalmalıdır.

---

## 3. Şablondaki Kritik Alanlar
| Alan | Ne İçermeli? | Örnek |
| :--- | :--- | :--- |
| **Başlık** | Kısa, açıklayıcı ve ilgili modülü işaret eden | *"Checkout Sepette Kupon 500 Hatası"* |
| **Ortam Bilgisi** | Sürüm, tarayıcı, cihaz ve ortam (`prod/staging/local`) | `v2.4.1 / Chrome / Production` |
| **Yeniden Üretme Adımları** | Hataya giden kesin yolu gösteren numaralı adımlar | `1. Sepete ürün ekle -> 2. Kupon gir -> 3. Öde` |
| **Beklenen vs. Gerçekleşen** | İki davranışın yan yana/net karşılaştırması | Beklenen: İndirim uygulanması / Gerçekleşen: `500` hatası |
| **Loglar ve Ekler** | API logları, stack trace, ekran görüntüsü veya kısa kayıt | Stack trace + 10–15 sn ekran videosu |

---

## 4. Projeye Nasıl Eklenir?
* Şablon, projenin `.github/ISSUE_TEMPLATE/` klasörüne bir **Markdown (`.md`)** dosyası olarak hemen eklenebilir.
* Hatanın özeti, ortam bilgisi, numaralı yeniden üretme adımları, beklenen ve gerçekleşen davranış bölümleri ile log/ekler tek yapı altında toplanır.

---

## 5. Ekstra Hız Kazandıran 3 Pratik Yöntem
1. **10–15 Saniyelik Kısa Video Kaydı:** Özellikle UI ve akış hatalarında 10 satır metinden çok daha hızlı fikir verir.
2. **"Son Deploy Öncesi Çalışıyor" Notu:** Regresyon durumlarında `git bisect` ile hatalı commit incelemesini hızlandırır.
3. **Sürekli Sadeleştirme:** Ekip geri bildirimine göre kullanılmayan gereksiz soruları eleyip şablonu her zaman sade tut.
