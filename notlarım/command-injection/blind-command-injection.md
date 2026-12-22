# Blind Command Injection

> **Tek cümlede:** Komut çalışır ama **çıktısı görünmez**; çalıştığı dolaylı izlerden anlaşılır.

## 1. Dolaylı izler
- **Yanıt süresi:** `; sleep 10` sonrası yanıt gecikiyor mu?
- **Hata mesajları:** Uygulamanın davranışı değişiyor mu?
- **Harici etkileşim:** Sunucu, saldırganın kontrolündeki bir makineye istek atıyor mu?

## 2. Basit örnek

```php
$host = $_GET['host'];
$ping_result = shell_exec("ping -c 1 " . $host);
```

Kullanıcı yalnızca "erişilebilir / erişilemez" mesajını görür. Girdi doğrulanmadığı için komut eklenebilir.

## 3. Senaryo: User-Agent kaydı

### Adım 1: İncele
- Uygulama tarayıcının `User-Agent` bilgisini kaydettiğini söylüyor.
- Bu başlık istemci tarafından **değiştirilebilir**.
- Burp Suite'te `whoami`, `ls` gibi komutların çıktısı yanıtta görünmüyor.

### Adım 2: Referans ölç
Normal istek yaklaşık **176 ms** sürüyor.

### Adım 3: Hipotez kur
Tahmin edilen komut:
```bash
echo '$userAgent' >> ./logs/user_agent.log
```

### Adım 4: Sına
Payload: `'; sleep 10'`

```bash
echo ''; sleep 10'' >> ./logs/user_agent.log
```

| Parça | Görevi |
|---|---|
| İlk `'` | Koddaki açık tırnağı kapatır |
| `;` | Yeni komut başlatır |
| `sleep 10` | Gecikme yaratır |
| Son `'` | Koddaki kapanış tırnağıyla eşleşir |

**Sonuç:** Yanıt **10.250 ms** (yaklaşık 10,25 sn). Zafiyet doğrulandı.

## 4. Kaynak kod

### ❌ Zafiyetli
```php
$userAgent = $_SERVER['HTTP_USER_AGENT'];
$command = "echo '$userAgent' >> ./logs/user_agent.log";
exec($command);
```

### ✅ Belgedeki düzeltme
```php
$safeUserAgent = escapeshellarg($userAgent);
$command = "echo $safeUserAgent >> ./logs/user_agent.log";
exec($command);
```

`escapeshellarg()` tırnakları kendisi eklediği için komutta ayrıca `'...'` yazılmaz.

> **Belgede olmayan ek not:** Dosyaya yazmak için shell'e gerek yoktur:
> ```php
> file_put_contents('./logs/user_agent.log', $userAgent . PHP_EOL, FILE_APPEND);
> ```

## 5. Result-based ve Blind
Farkı kendi cümlelerinle doldur:

| | Result-based | Blind |
|---|---|---|
| Çıktı görünür mü? | | |
| Nasıl doğrulanır? | | |

## 6. Kendini yokla
1. Tek bir gecikme neden kesin kanıt olmayabilir? Emin olmak için deneyi nasıl değiştirirdin?
2. Payload'daki son `'` silinirse ne olur?
3. `sleep` ile yalnızca "çalıştı" bilgisini alıyorsun. Gecikmeyi bir **koşula** bağlayabilseydin ne öğrenebilirdin?
