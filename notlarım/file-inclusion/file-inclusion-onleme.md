# File Inclusion: Önleme Yöntemleri

## 1. Girdi Doğrulama (Input Validation)
- **Beyaz liste (whitelist):** Yalnızca belirli, önceden tanımlı dosyaların dahil edilmesine izin ver.
- **Regex:** Dosya yolu/adını belirli bir desenle eşleştirerek doğrula.
- **Uzantı kontrolü:** Uzantıyı sabitle (ör. yalnızca `.php`) — ama **tek başına yeterli değil** (bkz. bypass notundaki null byte ve önek atlatma örnekleri).

## 2. Path Traversal Önleme
- **`realpath()` kullanımı:** Dosya yolunu çözümle ve sonucun beklenen dizin içinde kalıp kalmadığını kontrol et.
- **Dizin sabitleme (chroot jail):** Uygulamayı belirli bir dizinle sınırlandır, dışarı çıkışı tamamen engelle.

## 3. Dosya Dahil Etme Kısıtlamaları
- **Tam yol (full path) kullanımı:** Dinamik girdi yerine sabit, önceden tanımlı yollar kullan.
- **Dış kaynak kısıtlaması:** URL tabanlı dosya dahil etmeye izin verme (RFI'yi doğrudan engeller).

## 4. Dosya İzinleri ve Güvenlik
- **Dosya izinleri:** `chmod` ile minimum gerekli izinleri ver.
- **Dosya sahipliği:** Sahip/grup kontrolü yaparak yalnızca yetkili kullanıcıların erişimini sağla.

## 5. Kod İnceleme ve Güvenlik Testleri
- **Kod incelemesi:** Manuel + otomatik araçlarla düzenli kontrol.
- **Sızma testleri:** Düzenli pentest ile zafiyetleri erken tespit et.

## 6. WAF (Web Application Firewall)
- **WAF kullanımı:** ModSecurity gibi araçlarla saldırıları otomatik engelle.
- **Özel kurallar:** Belirli saldırı türlerine yönelik özelleştirilmiş kurallar tanımla.

## Özet
| Katman | Ana Önlem |
|---|---|
| Girdi | Whitelist + regex (uzantı kontrolü tek başına yetersiz) |
| Yol | `realpath()` + chroot |
| Dahil etme | Sabit yol, dış kaynak yasağı |
| Dosya sistemi | Minimum izin, doğru sahiplik |
| Süreç | Kod incelemesi + sızma testi |
| Ağ katmanı | WAF |

## Ek notlar (kaynak metinde yok)
- Bu altı katman birbirini **tamamlar**, birbirinin yerine geçmez: WAF tek başına yeterli değildir (bypass notundaki encoding teknikleri WAF'ı atlatmak için kullanılır), kod seviyesinde whitelist + `realpath()` asıl kalıcı çözümdür.
- `realpath()`, path traversal'ı (`../`) çözümleyip gerçek mutlak yolu verir; bu yüzden "beklenen dizin içinde mi" kontrolü `str_replace('../', '')` gibi yüzeysel filtrelerden çok daha güvenilirdir çünkü tek seferlik değil, yolun **nihai halini** değerlendirir.
