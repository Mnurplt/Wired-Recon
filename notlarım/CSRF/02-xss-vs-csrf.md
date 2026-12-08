# 2. XSS vs CSRF

> **Tek cümlede özet:** **XSS**, kurbanın tarayıcısında keyfi JavaScript çalıştıran "çift yönlü" bir zafiyetken; **CSRF**, yanıtı okuyamadan kurban adına istek gönderilmesini sağlayan "tek yönlü" bir zafiyettir.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - XSS ile CSRF arasındaki temel teknik farkları,
> - XSS'in neden genellikle CSRF'ten daha yüksek etkiye sahip olduğunu,
> - CSRF token'larının hangi durumlarda XSS sömürüsünü engelleyebileceğini ve bunun kritik istisnalarını.

**Kaynak:** PortSwigger Web Security Academy — [XSS vs CSRF](https://portswigger.net/web-security/csrf/xss-vs-csrf)

---

## 1. XSS ve CSRF Arasındaki Fark Nedir?

- **[Cross-Site Scripting (XSS)](https://portswigger.net/web-security/cross-site-scripting):** Saldırganın, kurban kullanıcının tarayıcısında hedef site bağlamında keyfi JavaScript kodu çalıştırmasına olanak tanır.
- **[Cross-Site Request Forgery (CSRF)](https://portswigger.net/web-security/csrf):** Saldırganın, kurban kullanıcıya kendi niyeti dışında hedef sitede işlem yaptırmasına olanak tanır.

### Neden XSS Genellikle Daha Ciddi Sonuçlar Doğurur?

| Karşılaştırma Kriteri | CSRF | XSS |
| --- | --- | --- |
| **Etki kapsamı** | Genellikle uygulamanın savunmayı unuttuğu yalnızca bir veya birkaç işlemle sınırlıdır. | Zafiyet hangi işlevde olursa olsun, kullanıcının yapabildiği **her türlü işlemi** tetikleyebilir. |
| **İletişim yönü** | **Tek yönlü (*one-way*):** İstek göndertilebilir ancak dönen HTTP yanıtı okunamaz. | **Çift yönlü (*two-way*):** Enjekte edilen script istek atabilir, yanıtları okuyabilir ve veriyi saldırganın alan adına sızdırabilir. |
| **CSRF token'ları karşısında** | Geçerli CSRF token'ı varsa engellenebilir. | Sayfayı okuyup geçerli CSRF token'ını aldıktan sonra korumalı işlemleri de tetikleyebilir. |

---

## 2. CSRF Token'ları XSS Saldırılarını Önleyebilir mi?

Bazı **Reflected XSS** saldırıları, etkili bir CSRF token doğrulaması sayesinde gerçekten engellenebilir.

Örneğin doğrudan sömürülebilen basit bir Reflected XSS uç noktası düşünelim:

```text
https://insecure-website.com/status?message=<script>/*+Bad+stuff+here...+*/</script>
```

Eğer aynı işlev bir CSRF token'ı gerektiriyorsa:

```text
https://insecure-website.com/status?csrf-token=CIwNZNlR4XbisJF39I8yWnWX9wX4WFoz&message=<script>/*+Bad+stuff+here...+*/</script>
```

Sunucu token'ı düzgün biçimde doğruluyor ve geçersiz/eksik token içeren istekleri reddediyorsa, saldırgan kurban için geçerli bir cross-site istek oluşturamayacağı için bu Reflected XSS'in doğrudan sömürülmesi engellenir. Bunun nedeni, Reflected XSS'in doğası gereği bir **cross-site request** gerektirmesidir.

### Kritik İstisnalar ve Sınırlamalar

> [!IMPORTANT]
> CSRF token'ları tek başına XSS koruması olarak görülmemelidir; aşağıdaki üç önemli istisna her zaman geçerlidir:

1. **Korumasız başka bir uç nokta varsa:** Sitenin herhangi bir başka yerinde CSRF token'ı ile korunmayan bir Reflected XSS zafiyeti bulunuyorsa, o zafiyet normal şekilde sömürülebilir.
2. **Sitede herhangi bir sömürülebilir XSS varsa CSRF koruması düşer:** Çalıştırılabilen bir XSS payload'u, hedef sayfaya istek atıp geçerli CSRF token'ını yanıt içinden okuyabilir ve ardından CSRF korumalı işlemleri bile kurban adına gerçekleştirebilir.
3. **Stored XSS'e karşı koruma sağlamaz:** CSRF token'ı ile korunan bir sayfa aynı zamanda bir **Stored XSS** çıktısının görüntülendiği noktaysa, kullanıcı sayfayı normal biçimde ziyaret ettiğinde payload yine çalışır.
