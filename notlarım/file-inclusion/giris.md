# File Inclusion: Giriş

## Nedir?
Web uygulaması, dahil edeceği dosyayı belirleyen **kullanıcı girdisini doğrulamadığında** ortaya çıkar. Saldırgan sunucudaki dosyalara erişebilir veya uzaktan zararlı dosya dahil edebilir.

## Türleri

| | LFI (Local File Inclusion) | RFI (Remote File Inclusion) |
|---|---|---|
| Dosyanın yeri | Hedef sunucu | Saldırganın sunucusu |
| Temel etki | Hassas dosyaları okuma, sunucu hakkında bilgi edinme | Zararlı kod çalıştırma, sunucuyu ele geçirme |

## Neden oluşur?
Uygulama, dinamik dahil etme için kullanıcıdan dosya adı veya yolu alır ve bunu kontrol etmeden kullanır.

## Örnek

```php
<?php
    $file = $_GET['page'];
    include($file);
?>
```

- `page` parametresi doğrudan `include` fonksiyonuna gidiyor.
- `page=../../../etc/passwd` gönderilirse sunucudaki `passwd` dosyası okunabilir.
- `../` bir üst dizine çıkar (path traversal).

## Riskler
- **Bilgi sızması:** Yapılandırma dosyaları, veritabanı bilgileri
- **Yetkisiz erişim:** Dosya sistemine erişim
- **Zararlı kod çalıştırma:** Özellikle RFI ile sunucu kontrolü
- **Servis kesintisi:** Sunucu işleyişinin bozulması

## Korunma
- **Girdi doğrulama:** Kullanıcı girdisini sıkı biçimde kontrol et.
- **Yol sabitleme:** Yalnızca belirli dizindeki belirli dosyalara izin ver.
- **WAF:** Zararlı istekleri tespit edip engelle.
- **Güncelleme:** Web uygulaması ve sunucu yazılımlarını güncel tut.

## Ek notlar (kaynak metinde yok)
- `include`, dosyadaki PHP kodunu **çalıştırır**, PHP olmayan içeriği ise çıktıya basar. Bu yüzden LFI yalnızca okumayla sınırlı kalmayabilir, bazı koşullarda kod çalıştırmaya (RCE) dönüşebilir.
- PHP'de `include` ile RFI için `allow_url_include` açık olmalıdır. Varsayılan olarak kapalıdır ve PHP 7.4'ten beri kullanımdan kaldırılmış (deprecated) durumdadır.
- En sağlam önlem **izin listesidir (allowlist)**. Kara liste filtreleri ve WAF atlatılabilir, tek başına yeterli değildir.
