# 5. Referer Tabanlı CSRF Savunmaları ve Atlatma Teknikleri

> **Tek cümlede özet:** Bazı uygulamalar CSRF token'ı yerine HTTP `Referer` başlığını kontrol ederek isteğin kendi alan adından gelip gelmediğini doğrulamaya çalışır; ancak başlığın tamamen gizlenebilmesi veya zayıf metin kontrolleri bu savunmayı kolayca atlatılabilir kılar.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - HTTP `Referer` başlığının ne olduğunu ve tarayıcılar tarafından nasıl eklendiğini,
> - `Referer` doğrulamasının başlık yokken atlandığı durumlarda `<meta name="referrer" content="never">` ile atlatmayı,
> - Zayıf başlangıç/içerme (*startsWith / contains*) doğrulamalarının alt alan adı veya query string ile nasıl aşıldığını,
> - Tarayıcıların query string'i kırpmasını önlemek için `Referrer-Policy: unsafe-url` başlığının kullanımını.

**Kaynak:** PortSwigger Web Security Academy — [Bypassing Referer-based CSRF defenses](https://portswigger.net/web-security/csrf/bypassing-referer-based-defenses)

---

## 1. HTTP `Referer` Başlığı Nedir?

HTTP **`Referer`** başlığı (HTTP standardında tarihsel olarak yanlış yazılmıştır), bir kaynağa yönlendiren veya form gönderen web sayfasının URL'sini taşıyan isteğe bağlı bir istek başlığıdır. Tarayıcılar bağlantı tıklama veya form gönderme işlemlerinde bu başlığı genellikle otomatik ekler. Ancak gizlilik nedenleriyle, yönlendiren sayfa bu başlığı gizleyebilir veya kısıtlayabilir.

---

## 2. `Referer` Doğrulamasının Başlık Varlığına Bağlı Olması

Bazı uygulamalar `Referer` başlığı istekte **varsa** doğrulama yapar, ancak başlık **hiç gönderilmezse** doğrulamayı atlar.

Bu durumda saldırgan, kurbanın tarayıcısının `Referer` başlığını göndermemesini sağlayarak korumayı aşabilir. En kolay yöntem, CSRF exploit'ini barındıran HTML sayfasına aşağıdaki `<meta>` etiketini eklemektir:

```html
<meta name="referrer" content="never">
```

- **Lab (Practitioner):** [CSRF where Referer validation depends on header being present](https://portswigger.net/web-security/csrf/bypassing-referer-based-defenses/lab-referer-validation-depends-on-header-being-present)

---

## 3. Zayıf `Referer` Doğrulamasını Atlatma

Bazı uygulamalar `Referer` başlığını yalnızca basit metin eşleştirmeleriyle kontrol eder:

| Zayıf Kontrol Türü | Örnek Atlatma (Bypass) URL'si |
| --- | --- |
| **Beklenen alan adıyla başlıyor mu?** (`startsWith`) | `http://vulnerable-website.com.attacker-website.com/csrf-attack` *(hedef alan adını kendi alan adının alt alan adı yapmak)* |
| **Beklenen alan adını içeriyor mu?** (`contains`) | `http://attacker-website.com/csrf-attack?vulnerable-website.com` *(hedef alan adını URL'nin query string kısmına eklemek)* |

### Tarayıcıların Query String Kırpması ve `Referrer-Policy: unsafe-url`

> [!IMPORTANT]
> Burp Suite üzerinde query string tabanlı bypass işe yarıyor gibi görünse de gerçek bir tarayıcıda PoC test edilirken çoğu modern tarayıcı gizlilik gerekçesiyle `Referer` başlığındaki **query string kısmını varsayılan olarak kırpar**.

Bu davranışı geçersiz kılmak için exploit'i barındıran sayfanın HTTP yanıtında aşağıdaki başlığın ayarlanması gerekir (burada **`Referrer`** doğru yazılır):

```http
Referrer-Policy: unsafe-url
```

Bu başlık sayesinde tarayıcı, query string dâhil olmak üzere tam URL'yi `Referer` başlığında gönderir.

- **Lab (Practitioner):** [CSRF with broken Referer validation](https://portswigger.net/web-security/csrf/bypassing-referer-based-defenses/lab-referer-validation-broken)
