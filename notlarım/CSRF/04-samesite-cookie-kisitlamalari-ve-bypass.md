# 4. SameSite Çerez Kısıtlamaları ve Atlatma Teknikleri

> **Tek cümlede özet:** `SameSite`, bir sitenin çerezlerinin başka sitelerden başlatılan isteklere ne zaman ekleneceğini kontrol eden tarayıcı güvenlik mekanizmasıdır; ancak **GET / method override**, **client-side redirect gadget'ları** ve **zafiyetli kardeş alan adları (sibling domains)** aracılığıyla atlatılabilir.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - `SameSite` bağlamında **site** (eTLD+1 + şema) ile **origin** (şema + alan adı + port) arasındaki farkı,
> - `Strict`, `Lax` ve `None` politikalarının davranışlarını ve Chrome'un varsayılan `Lax` kuralını,
> - `SameSite=Lax` kısıtlamasını `GET` istekleri ve `_method` override ile atlatmayı,
> - `SameSite=Strict` kısıtlamasını istemci tarafı yönlendirme (*client-side redirect*) gadget'larıyla aşmayı,
> - Kardeş alan adları (*sibling domains*) ve CSWSH (*Cross-Site WebSocket Hijacking*) risklerini.

**Kaynak:** PortSwigger Web Security Academy — [Bypassing SameSite cookie restrictions](https://portswigger.net/web-security/csrf/bypassing-samesite-restrictions)

---

## 1. SameSite Bağlamında "Site" ve "Origin" Farkı

- **Site:** Üst düzey alan adı (**TLD** / **eTLD**, ör. `.com`, `.net`, `.co.uk`) + bir alt seviye alan adı (**eTLD+1**) ve **URL şeması** (`http` / `https`).
- **Origin:** **Şema + tam alan adı + port** üçlüsü.

> [!IMPORTANT]
> **Kritik ayrım:** Bir istek **cross-origin** olmasına rağmen **same-site** olabilir; ancak tersi mümkün değildir. Bu nedenle aynı siteye ait başka bir alt alan adındaki JavaScript çalıştırma zafiyeti (XSS), site tabanlı savunmaları tüm kardeş alan adları için kırabilir.

| İstek Kaynağı | Hedef URL | Same-site? | Same-origin? |
| --- | --- | :---: | :---: |
| `https://example.com` | `https://example.com` | Evet | Evet |
| `https://app.example.com` | `https://intranet.example.com` | Evet | Hayır (farklı alan adı) |
| `https://example.com` | `https://example.com:8080` | Evet | Hayır (farklı port) |
| `https://example.com` | `https://example.co.uk` | Hayır (farklı eTLD) | Hayır (farklı alan adı) |
| `https://example.com` | `http://example.com` | Hayır (farklı şema) | Hayır (farklı şema) |

---

## 2. SameSite Kısıtlama Seviyeleri

Geliştiriciler `Set-Cookie` başlığı ile her çerez için `SameSite` seviyesini belirleyebilir:

```http
Set-Cookie: session=0F8tgdOhi9ynR1M9wa3ODa; SameSite=Strict
```

| Seviye | Tarayıcı Davranışı | Kullanım ve Notlar |
| --- | --- | --- |
| **`Strict`** | Hiçbir cross-site istekte çerez gönderilmez (adres çubuğundaki site ile hedef site eşleşmelidir). | En güvenli seçenektir; ancak cross-site bağlantılarla gelen kullanıcıların deneyimini olumsuz etkileyebilir. |
| **`Lax`** | Yalnızca **`GET` metodu** kullanıldığında **ve** istek **üst düzey bir gezinme (*top-level navigation*)** sonucu oluştuğunda (ör. bağlantıya tıklama) cross-site istekte çerez gönderilir. | Cross-site `POST`, `iframe`, `img` veya arka plan script isteklerinde çerez gönderilmez. **Chrome (2021'den beri) `SameSite` belirtilmemiş çerezlere varsayılan olarak `Lax` uygular.** |
| **`None`** | Tüm cross-site isteklerde çerez gönderilir (kısıtlama devre dışıdır). | **Mutlaka `Secure` bayrağıyla birlikte** kullanılmalıdır; aksi hâlde tarayıcı çerezi reddeder. Üçüncü taraf izleme çerezleri veya eski uygulamaların hızlı geçici çözümleri için görülür. |

```http
Set-Cookie: trackingId=0F8tgdOhi9ynR1M9wa3ODa; SameSite=None; Secure
```

---

## 3. `SameSite=Lax` Kısıtlamasını `GET` ve Method Override ile Atlatma

Bazı sunucular form verisi bekleyen uç noktalarda bile `GET` ve `POST` arasında ayrım yapmaz. `SameSite=Lax` çerezleri üst düzey `GET` gezinmelerinde gönderildiği için basit bir yönlendirme ile CSRF tetiklenebilir:

```html
<script>
  document.location = 'https://vulnerable-website.com/account/transfer-payment?recipient=hacker&amount=1000000';
</script>
```

### Method Override Parametresi ile Atlatma

Doğrudan `GET` kabul edilmese bile bazı web çatıları (*frameworks*), istek satırındaki HTTP metodunu geçersiz kılan özel parametreleri destekler. Örneğin **Symfony** formlardaki `_method` parametresini yönlendirmede öncelikli sayar:

```html
<form action="https://vulnerable-website.com/account/transfer-payment" method="GET">
  <input type="hidden" name="_method" value="POST">
  <input type="hidden" name="recipient" value="hacker">
  <input type="hidden" name="amount" value="1000000">
</form>
```

- **Lab (Practitioner):** [SameSite Lax bypass via method override](https://portswigger.net/web-security/csrf/bypassing-samesite-restrictions/lab-samesite-lax-bypass-via-method-override)

---

## 4. Site İçi Gadget'larla (`Client-Side Redirect`) `SameSite=Strict` Atlatma

Çerez `SameSite=Strict` ile işaretlenmişse hiçbir cross-site istekte gönderilmez. Ancak hedef site içinde, saldırganın kontrol edebildiği bir girdiden (ör. URL parametresi) hedef adres üreten bir **istemci tarafı yönlendirme (*client-side redirect / DOM-based open redirection*)** bulunuyorsa bu kısıtlama aşılabilir:

- Tarayıcı, istemci tarafı yönlendirme sonucu oluşan ikinci isteği **bağımsız bir same-site isteği** olarak değerlendirir.
- Dolayısıyla `SameSite=Strict` olsa bile tüm site çerezleri bu ikinci isteğe eklenir.

> [!NOTE]
> **Sunucu tarafı yönlendirmeler (*server-side redirects* — `301`/`302`) aynı şekilde çalışmaz.** Tarayıcı, yönlendirmenin ilk başta cross-site bir istekten kaynaklandığını bilir ve çerez kısıtlamalarını uygulamaya devam eder.

- **Ek Okuma:** [DOM-based open redirection](https://portswigger.net/web-security/dom-based/open-redirection)
- **Lab (Practitioner):** [SameSite Strict bypass via client-side redirect](https://portswigger.net/web-security/csrf/bypassing-samesite-restrictions/lab-samesite-strict-bypass-via-client-side-redirect)

---

## 5. Zafiyetli Kardeş Alan Adları (*Sibling Domains*) ve CSWSH

Cross-origin bir istek aynı zamanda **same-site** olabildiğinden, saldırı yüzeyi incelenirken tüm kardeş alt alan adları (*sibling domains*) mutlaka değerlendirilmelidir:
- Kardeş bir alt alan adında bulunan **XSS** gibi keyfi ikincil istek tetikleyebilen zafiyetler, site tabanlı `SameSite` savunmalarını tamamen geçersiz kılar.
- Hedef uygulama **WebSockets** kullanıyorsa, WebSocket el sıkışmasını (*handshake*) hedef alan **Cross-Site WebSocket Hijacking (CSWSH)** (temelde WebSocket odaklı CSRF) riski de ayrıca test edilmelidir ([WebSocket vulnerabilities](https://portswigger.net/web-security/websockets)).
