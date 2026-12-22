# Command Injection: Giriş

> **Tek cümlede:** Kullanıcı girdisi güvenli işlenmediğinde, saldırganın sunucuda işletim sistemi komutu çalıştırabilmesidir.

## 1. Nasıl çalışır?

Uygulamalar dosya işlemi, sistem bilgisi alma veya dış sistemlerle iletişim için işletim sistemine komut gönderebilir. Girdi (form alanı, URL parametresi vb.) bu komuta doğrulanmadan eklenirse açık doğar.

```mermaid
flowchart LR
    A[Savunmasız girdi alanını bul] --> B[Hazırlanmış komutu ekle] --> C[Sunucu komutu çalıştırır]
```

## 2. Etkileri

| Etki | Ne olur? |
|---|---|
| Uzaktan Kod Yürütme (RCE) | Saldırgan hedefte kod çalıştırır, zararlı yazılım yükleyebilir |
| Yetki Yükseltme | Sistemdeki yetkilerini artırır |
| Veri Sızıntısı | Parolalar, kimlik bilgileri gibi hassas verilere erişir |
| Hizmet Reddi (DoS) | Sistem çöker veya hizmetler durur |

## 3. Temel kavramlar

### Sistem tarafı
- **İşletim Sistemi (OS):** Donanım ile yazılım arasındaki iletişimi sağlar. Beş ana işlevi: kaynak, dosya, işlem ve giriş/çıkış yönetimi ile kullanıcı arabirimi.
- **Shell:** Kullanıcı komutlarını kabul edip işleyen kabuk programı.

### Saldırı tarafı

| Kavram | Anlamı |
|---|---|
| **Bind Shell** | Hedefte port açılır, **saldırgan hedefe** bağlanır |
| **Reverse Shell** | **Hedef, saldırgana** bağlanır |
| **Payload** | Hedefte çalıştırılmak istenen zararlı kod veya komut |
| **Exploit** | Açığı kullanarak istenmeyen davranışı tetikleyen kod |

**Code Injection ile farkı:** Code Injection'da enjekte edilen şey programlama dilinde kod, Command Injection'da ise sistem komutudur.

## 4. Savunma

| Yöntem | Ne yapar? | Not |
|---|---|---|
| **Input Validation** | Girdinin beklenen format ve kriterlere uyduğunu kontrol eder | Temel önlem |
| **Whitelisting** | Yalnızca izin verilenleri kabul eder | Daha güvenli yaklaşım |
| **Blacklisting** | Zararlı karakter ve komutları engeller | Tek başına güvenilmez |
| **Input Sanitization** | Zararlı karakterleri temizler veya etkisizleştirir | Ek katman |
| **Sandboxing** | İşlemi izole ortamda çalıştırır | Zararı sınırlar |

> **Belgede olmayan ek not:** En sağlam önlem, mümkünse shell komutu hiç çağırmamak ve dilin kendi kütüphane fonksiyonlarını kullanmaktır.

## 5. Kendini yokla
Önce nota bakmadan cevapla.

1. Bu zafiyette **bilinmeyen** ne, **veri** ne? Saldırgan neyi kontrol ediyor, neyi kontrol edemiyor?
2. Hedefin güvenlik duvarı dışarıdan gelen bağlantıları engelliyorsa hangi shell türü denenir? Neden?
3. Blacklisting neden atlatılabilir? Aklına bir örnek geliyor mu?
4. Bir "ping at" özelliği tasarlasan, girdiyi nasıl sınırlandırırdın?
