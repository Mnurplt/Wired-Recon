# Unrestricted File Upload (Kısıtlamasız Dosya Yükleme): Giriş

## 1. Nedir?

Web uygulamalarında dosya yükleme işlevinin **güvensiz geliştirilmesinden** doğan zafiyettir.

- Dosya yükleme modern uygulamalarda kritik bir işlevdir (dosya ekleme, profil fotoğrafı değiştirme).
- Güvenli geliştirilmezse ciddi risklere yol açar ve **Remote Code Execution (RCE, uzaktan kod çalıştırma)** ile sonuçlanabilir.

## 2. Zafiyet Mekanizması

Uygulama, kullanıcının yüklediği dosyayı **yeterli güvenlik kontrolü yapmadan** kabul ettiğinde oluşur. Genellikle doğrulanmayan şeyler: **tür, boyut, ad, içerik**.

**Akış:**

1. **Dosya yükleme:** Kullanıcı dosya yükler (ör. profil fotoğrafı formu).
2. **Yetersiz doğrulama:** Dosyanın türü, boyutu veya içeriği yeterince kontrol edilmez.
3. **Kabul:** Sunucu dosyayı kabul eder ve belirli bir dizine kaydeder.
4. **Saldırgan kontrolü:** Saldırgan zararlı dosya yükleyerek sunucuda keyfi kod çalıştırabilir veya hassas verilere erişebilir.

> **Özet:** Sunucuya keyfi dosya yüklenebilmesi, sunucunun kontrolünün ele geçirilmesine kadar gidebilir.

## 3. Saldırının Etkileri

Etkiler çok ciddidir ve çoğu zaman **sistemin tamamen ele geçirilmesine** yol açabilir.

| Etki | Açıklama |
|---|---|
| **Unauthorized Access** (yetkisiz erişim) | Sunucudaki hassas dosya ve verilere erişim |
| **Data Manipulation** (veri manipülasyonu) | Veriyi değiştirme, silme veya yeni veri ekleme |
| **Service Disruption** (hizmet kesintisi) | Kritik servisleri durdurma veya aksatma |
| **Backdoor Installation** (arka kapı kurma) | Sunucuda arka kapı oluşturup gelecekteki saldırılara zemin hazırlama |

## 4. Temel Kavramlar

Zafiyetin **tespit** ve **istismar** aşamalarında sık geçen bu terimler, zafiyeti belirlemeyi ve önlemeyi anlamak için gereklidir.

### Saldırganın yüklediği veya kurduğu şeyler
- **Backdoor:** Sisteme kalıcı erişim sağlamak için saldırganın kurduğu gizli betik veya yazılım. Sonradan sisteme tekrar girmeyi sağlar.
- **Web Shell:** Sunucuda komut çalıştırmak için yüklenen betik. Genellikle PHP, ASP veya başka bir sunucu taraflı dille yazılır.

### Kontrol mekanizmaları ve atlatma yolları
- **File Extension (dosya uzantısı):** Dosya adının türü belirten son eki. Saldırgan kontrolü atlatmak için uzantıyı değiştirebilir (ör. engellenen `.php` yerine `.phtml` veya `.php5`).
- **Whitelist / Blacklist:** İzin verilen (whitelist) veya yasaklanan (blacklist) dosya türlerini tanımlayan güvenlik politikaları. Saldırgan bu listeleri atlatmak için farklı teknikler kullanabilir.
- **MIME Type:** Dosya türünü belirten ve sunucuya dosyayı nasıl işleyeceğini söyleyen internet standardı. Saldırgan yanlış MIME type kullanarak kontrolü atlatabilir.
  - Örnekler: `image/jpeg`, `image/png`, `text/html`, `application/json`
- **File Size Limit (boyut sınırı):** Yüklenecek dosyanın azami boyutunu belirleyen kural. Saldırgan sınırı aşmak için dosya sıkıştırma veya parçalama tekniklerini kullanabilir.

### İlişkili teknikler
- **File Inclusion:** Bir dosyanın içeriğini başka bir dosyaya dahil etme işlemi. Saldırgan, dosya yükleme zafiyetini kullanarak zararlı dosyaları dahil edebilir.
- **Directory Traversal:** Dosya sistemine yetkisiz erişim tekniği. Saldırgan dosya yollarını manipüle ederek dizin yapısında gezinir.

## 5. Nerelerde Görülür?

| Yer | Açıklama |
|---|---|
| **Web uygulamaları** | Özellikle dosya yüklemeye izin veren form ve işlevler |
| **CMS (içerik yönetim sistemleri)** | Dosya yüklemeye izin veren sistemler |
| **Dosya paylaşım platformları** | Dosya yükleme ve paylaşma |
| **İşletim sistemi betikleri** | Kullanıcıların yüklediği dosyaları işleyen betikler |

## 6. Örnek Senaryolar

**Profil fotoğrafı:** Sosyal medya platformunda saldırgan, **resim gibi görünen** zararlı bir dosya yükler ve sunucuda komut çalıştırabilir.

**CV yükleme:** İş başvuru portalında saldırgan, **PDF kılığındaki** zararlı bir dosya yükler ve sunucunun kontrolü ele geçirilir.

## Hızlı Özet

- **Kök neden:** Tür, boyut, ad ve içerik doğrulamasının eksikliği.
- **Akış:** Yükleme → yetersiz doğrulama → kabul ve kayıt → saldırgan kontrolü.
- **En ağır sonuç:** RCE ve sistemin tamamen ele geçirilmesi.
- **Etkiler:** Yetkisiz erişim, veri manipülasyonu, hizmet kesintisi, arka kapı.
