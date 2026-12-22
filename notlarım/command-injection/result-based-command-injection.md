# Result-based Command Injection

> **Tek cümlede:** Enjekte edilen komutun **çıktısı doğrudan görülebilir**, böylece saldırının işe yaradığı hemen doğrulanır.

## 1. En basit örnek

```php
<?php
$user_command = $_GET['cmd'];
system($user_command);
?>
```

Parametre doğrudan `system()`'e gider. `?cmd=ls` sunucudaki dosyaları listeler.

## 2. Örnek senaryo: DNS Lookup

### Adım 1: Uygulamayı incele
- `google.com` sorgulanır, sonuç sayfaya basılır.
- Terminalde `nslookup google.com` benzer çıktı verir.
- **Hipotez:** Arka planda bir sistem aracı (`nslookup`, `dig` vb.) çalışıyor.

### Adım 2: Hipotezi sına

| Payload | Mantık |
|---|---|
| `; whoami` | Önceki komuttan sonra çalışır |
| `google.com && ls` | Önceki **başarılıysa** çalışır |
| `\|\| whoami` | Önceki **başarısızsa** çalışır |
| `\| whoami` | Önceki komutun çıktısı buna aktarılır |

### Adım 3: Sonucu yorumla
- `whoami` çıktısı: **`www-data`**, yani web sunucusunun sınırlı yetkili kullanıcısı.
- `ls` dizindeki dosyaları listeler.
- Zafiyet doğrulanmıştır. Yapılabilecekler bu kullanıcının yetkileriyle sınırlıdır.

## 3. Kaynak kod

### ❌ Zafiyetli
```php
$query = $_POST['query'];
$command = "nslookup $query";
exec($command, $output);
```

### ✅ Belgedeki düzeltme
```php
$query = $_POST['query'];
$safe_query = escapeshellarg($query);
$command = "nslookup $safe_query";
exec($command, $output);
```

`escapeshellarg()` girdiyi **tek bir argüman** haline getirir, böylece `;` veya `&&` operatör olarak yorumlanmaz.

`htmlspecialchars()` ise çıktıyı ekrana güvenli basar (XSS önlemi). Command Injection'ı **engellemez**.

> **Belgede olmayan ek not:** `escapeshellarg()` tek başına her şeyi çözmez. `-` ile başlayan bir girdi `nslookup` tarafından **seçenek** olarak okunabilir (argument injection). Bu yüzden girdinin geçerli bir alan adı olduğu da kontrol edilmelidir:
> ```php
> if (!filter_var($query, FILTER_VALIDATE_DOMAIN, FILTER_FLAG_HOSTNAME)) {
>     exit('Geçersiz alan adı');
> }
> ```

## 4. Kendini yokla
1. `; whoami` gönderildiğinde sunucuda oluşan komut satırının tamamını yaz.
2. `|| whoami` denemesinde `whoami` çalıştıysa, `nslookup`'ın çıkış durumu hakkında ne söyleyebilirsin? Bunu terminalde nasıl doğrularsın?
3. `escapeshellarg()` uygulandıktan sonra `google.com; whoami` girdisine ne olur?
4. Çıktı ekrana **basılmasaydı**, komutun çalıştığını nasıl anlardın?
