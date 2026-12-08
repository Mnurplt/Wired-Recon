# 6. CSRF Zafiyetlerini Önleme ve Savunma Rehberi

> **Tek cümlede özet:** CSRF'e karşı en güçlü koruma, **yüksek entropili, oturuma bağlı ve istisnasız doğrulanan CSRF token'ları** ile **açıkça tanımlanmış `SameSite=Strict` çerez politikalarını** birlikte (derinlemesine savunma) uygulamaktır.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - Güvenli bir CSRF token'ının nasıl üretilmesi, iletilmesi ve doğrulanması gerektiğini,
> - Hidden form alanı, URL query string, özel HTTP başlığı ve çerez yaklaşımlarının güvenlik farklarını,
> - `SameSite` politikasının neden varsayılana bırakılmadan açıkça `Strict` olarak ayarlanması gerektiğini,
> - Cross-origin / same-site saldırılarına karşı içerik izolasyonunun önemini.

**Kaynak:** PortSwigger Web Security Academy — [How to prevent CSRF vulnerabilities](https://portswigger.net/web-security/csrf/preventing)

---

## 1. CSRF Token Kullanımı

CSRF saldırılarına karşı en sağlam savunma, hassas işlemlerde bir **CSRF token** kullanmaktır. Bir CSRF token'ı şu **3 temel ölçütü** karşılamalıdır:

1. **Tahmin edilemez ve yüksek entropili olmalıdır** (oturum token'ları ile aynı kriptografik güçte).
2. **Kullanıcının oturumuna sıkı biçimde bağlı olmalıdır.**
3. **İlgili işlem yürütülmeden önce her durumda katı biçimde doğrulanmalıdır.**

### 1.1. CSRF Token Nasıl Üretilmelidir?

- Kriptografik olarak güvenli bir sözde rastgele sayı üreteci (**CSPRNG**) kullanılmalıdır (oluşturulma zaman damgası + statik bir gizli değerle beslenerek).
- Ek güvence isteniyorsa CSPRNG çıktısı kullanıcıya özgü bir entropi değeriyle birleştirilip güçlü bir **hash** fonksiyonundan geçirilebilir. Bu yöntem, saldırganın kendi hesabından topladığı token örneklerini analiz etmesini daha da zorlaştırır.

### 1.2. CSRF Token Nasıl İletilmelidir?

CSRF token'ları yaşam döngüleri boyunca bir **sır (*secret*)** gibi korunmalıdır.

| İletim Yöntemi | Değerlendirme |
| --- | --- |
| **POST formunda gizli alan (`<input type="hidden">`)** | **Önerilen standart yöntem.** Token, HTML belgesinde mümkün olduğunca **en başa** (kullanıcı kontrollü verilerden ve diğer alanlardan önce) yerleştirilmelidir; böylece HTML enjeksiyonu / içerik yakalama teknikleri zorlaşır. |
| **Özel HTTP başlığı (*Custom Request Header*)** | Tarayıcılar varsayılan olarak cross-domain özel başlık gönderimine izin vermediği için ek bir savunma katmanı sunar. Ancak yalnızca **XHR / Fetch** istekleriyle kullanılabilir, klasik HTML formlarıyla kullanılamaz. |
| **URL Query String** | **Daha az güvenlidir:** İstemci ve sunucu günlüklerine (log) kaydedilir, HTTP `Referer` başlığıyla üçüncü taraflara sızabilir ve tarayıcı adres çubuğunda görünür. |
| **Çerezler (*Cookies*)** | **Önerilmez:** CSRF token'ları çerez içinde taşınmamalıdır. |

Önerilen gizli form alanı örneği:

```html
<input type="hidden" name="csrf-token" value="CIwNZNlR4XbisJF39I8yWnWX9wX4WFoz" />
```

### 1.3. CSRF Token Nasıl Doğrulanmalıdır?

- Üretilen token, sunucu tarafında **kullanıcının oturum verisi (*session data*) içinde** saklanmalıdır.
- Doğrulama gerektiren her istekte, gelen token ile kullanıcının oturumundaki kayıtlı token'ın birebir eşleştiği doğrulanmalıdır.
- Doğrulama **HTTP metodundan (`GET`/`POST` vb.) ve `Content-Type` başlığından bağımsız olarak** her zaman yapılmalıdır.
- İstek hiç token içermiyorsa, tıpkı geçersiz bir token gönderilmiş gibi **reddedilmelidir**.

---

## 2. `SameSite=Strict` Çerez Kısıtlamaları Kullanın

Güçlü CSRF token doğrulamasına ek olarak, üretilen her çerez için `SameSite` niteliği **açıkça** tanımlanmalıdır:

- Tarayıcıların varsayılan `Lax` politikasına güvenmek tek başına yeterli değildir; hem tarayıcılar arası tutarsızlıklar vardır hem de `Lax` kısıtlaması `Strict`'e kıyasla daha kolay atlatılabilir.
- Varsayılan olarak **`SameSite=Strict`** kullanılmalı; yalnızca geçerli bir iş gereksinimi varsa `Lax` seviyesine düşürülmelidir.
- Güvenlik sonuçları tam olarak anlaşılmadan asla **`SameSite=None`** kullanılmamalıdır.

---

## 3. Cross-Origin, Same-Site Saldırılarına Dikkat Edin

> [!IMPORTANT]
> Doğru yapılandırılmış `SameSite` kısıtlamaları cross-site saldırılara karşı iyi koruma sağlar; ancak **cross-origin ama same-site** saldırılara karşı tamamen etkisizdir.

- Kullanıcıların yüklediği dosyalar gibi güvensiz içerikler mümkünse hassas işlev ve verilerin bulunduğu siteden **ayrı bir site (farklı eTLD+1)** üzerinde izole edilmelidir.
- Güvenlik testlerinde aynı siteye ait tüm kardeş alan adları (*sibling domains*) ve saldırı yüzeyleri eksiksiz denetlenmelidir.

---

## 4. Pentest Sırasında CSRF Tespit Pratikleri

> [!NOTE]
> **Değerlendirme Kontrol Listesi (*Key Practices for Testing CSRF*):** CSRF zafiyetlerinin nasıl sömürüldüğünü öğrendikten sonra, bir güvenlik testi sırasında olası CSRF zayıflıklarını hızlıca tespit etmek için şu 5 pratik izlenmelidir:
> 1. **Durum değiştiren (*state-changing*) isteklere odaklan:** Parola değişikliği, e-posta güncelleme, hesap ayarları veya finansal işlemler gibi veri/durum değiştiren uç noktalara öncelik ver.
> 2. **İstekleri CSRF token açısından incele:** Hassas işlemlerde CSRF token bulunup bulunmadığını, varsa statik veya tahmin edilebilir olup olmadığını kontrol et.
> 3. **HTTP metodlarını analiz et:** Hassas işlemler normalde `POST` kullanmalıdır; kritik işlemler `GET` üzerinden yapılıyorsa `<img>` etiketi veya basit bağlantılarla sömürülmesi çok daha kolaydır.
> 4. **İstekleri uygulama dışından test et:** İsteği kopyalayıp harici bir HTML sayfası üzerinden tekrar üret; ek bir doğrulama olmadan işlem başarılı oluyorsa uç nokta muhtemelen CSRF'e açıktır.
> 5. **Çerez davranışını gözlemle:** Kimlik doğrulamanın yalnızca oturum çerezlerine dayanıp dayanmadığını kontrol et; uygulama istek kaynağını (*origin*) doğrulamadan oturum çerezi taşıyan istekleri otomatik kabul ediyorsa CSRF mümkün hâle gelir.
