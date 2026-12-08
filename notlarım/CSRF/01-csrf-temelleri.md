# 1. Cross-Site Request Forgery (CSRF) Temelleri

> **Tek cümlede özet:** CSRF, saldırganın oturumu açık bir kullanıcıya haberi ve isteği olmadan hedef web uygulamasında işlem yaptırmasını sağlayan ve **Same-Origin Policy (SOP)** kısıtlamasını kısmen aşan bir web güvenlik zafiyetidir.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - CSRF'in ne olduğunu ve başarılı bir saldırının olası etkilerini,
> - Bir uç noktanın CSRF'e açık olması için gereken 3 temel koşulu,
> - Örnek HTTP isteği ve HTML PoC (Proof of Concept) yapısını,
> - Burp Suite ile CSRF PoC üretme ve saldırı iletim (delivery) yöntemlerini,
> - CSRF'e karşı kullanılan 3 ana savunma mekanizmasının genel özetini.

**Kaynak:** PortSwigger Web Security Academy — [All CSRF Labs](https://portswigger.net/web-security/all-labs#cross-site-request-forgery-csrf)

---

## 1. CSRF Nedir?

**Cross-Site Request Forgery (CSRF)**, bir saldırganın kullanıcıları kendi niyetleri dışında işlemler gerçekleştirmeye yönlendirmesine olanak tanıyan bir web güvenlik zafiyetidir. Farklı web sitelerinin birbirine müdahale etmesini engellemek için tasarlanan **Same-Origin Policy (SOP)** mekanizmasını kısmen aşmaya imkân verir.

## 2. CSRF Saldırısının Etkisi Nedir?

Başarılı bir CSRF saldırısında kurban kullanıcı farkında olmadan hedef uygulamada kritik bir eylem gerçekleştirir. Örnek senaryolar:
- Hesaptaki **e-posta adresini değiştirme** (ardından parola sıfırlama ile tam hesap ele geçirme),
- **Parola değiştirme**,
- **Para transferi** veya yetki değişikliği yapma.

Eğer kurban kullanıcı uygulama içinde ayrıcalıklı bir role (ör. yönetici/admin) sahipse, saldırgan uygulamanın tüm verileri ve işlevleri üzerinde tam kontrol elde edebilir.

---

## 3. CSRF Nasıl Çalışır? (3 Temel Koşul)

Bir CSRF saldırısının mümkün olabilmesi için **üç temel koşulun** aynı anda sağlanması gerekir:

| # | Koşul | Açıklama |
| :---: | --- | --- |
| **1** | **Anlamlı bir işlem (*Relevant action*)** | Saldırganın yaptırmak için motivasyonu olduğu bir aksiyon bulunmalıdır (ör. başka kullanıcıların yetkilerini değiştirmek veya kurbanın parolasını/e-postasını güncellemek). |
| **2** | **Çerez tabanlı oturum yönetimi (*Cookie-based session handling*)** | İşlem bir veya daha fazla HTTP isteğiyle yapılır ve uygulama isteği yapan kullanıcıyı doğrulamak için **yalnızca oturum çerezlerine (session cookies)** güvenir. |
| **3** | **Tahmin edilemeyen parametre olmaması (*No unpredictable request parameters*)** | İsteği gerçekleştiren parametrelerin tamamı saldırgan tarafından bilinebilir veya tahmin edilebilir olmalıdır (ör. parola değiştirme işleminde mevcut parolanın sorulması bu koşulu bozar). |

### Örnek Zafiyetli İstek

Bir uygulamanın e-posta değiştirme işlevi aşağıdaki gibi bir HTTP isteği gönderiyor olsun:

```http
POST /email/change HTTP/1.1
Host: vulnerable-website.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 30
Cookie: session=yvthwsztyeQkAPzeQ5gHgTvlyxHfsAfE

email=wiener@normal-user.com
```

Bu istek üç koşulu da karşılar:
1. E-posta değişikliği, parola sıfırlama üzerinden hesabın ele geçirilmesini sağlayabileceği için saldırgan açısından değerlidir.
2. Kullanıcı kimliği yalnızca `session` çerezi ile doğrulanmaktadır; ek bir token veya doğrulama mekanizması yoktur.
3. İstek parametresi (`email`) saldırgan tarafından kolayca belirlenebilir.

### Örnek CSRF PoC (HTML)

Saldırgan, kontrol ettiği bir sayfaya aşağıdaki HTML kodunu yerleştirir:

```html
<html>
  <body>
    <form action="https://vulnerable-website.com/email/change" method="POST">
      <input type="hidden" name="email" value="pwned@evil-user.net" />
    </form>
    <script>
      document.forms[0].submit();
    </script>
  </body>
</html>
```

Kurban kullanıcı bu sayfayı ziyaret ettiğinde sırasıyla şunlar gerçekleşir:
1. Saldırganın sayfası hedef siteye otomatik olarak `POST` isteği gönderir.
2. Kurban hedef sitede oturum açmışsa, tarayıcı (uygun `SameSite` kısıtlaması yoksa) oturum çerezini isteğe otomatik olarak ekler.
3. Hedef uygulama isteği kurban tarafından yapılmış normal bir istek gibi işler ve e-posta adresini değiştirir.

> [!IMPORTANT]
> **Not:** CSRF genellikle çerez tabanlı oturum yönetimi bağlamında anlatılsa da tarayıcının kimlik bilgilerini isteklere otomatik eklediği **HTTP Basic Authentication** ve **istemci sertifikası tabanlı kimlik doğrulama** senaryolarında da ortaya çıkabilir.

---

## 4. CSRF Saldırısı Nasıl Oluşturulur?

Çok sayıda parametre veya özel format içeren istekler için elle HTML yazmak zahmetli olabilir. **Burp Suite Professional** içindeki **CSRF PoC Generator** bu süreci kolaylaştırır:

1. Burp Suite Professional içinde test etmek istediğin isteği seç.
2. Sağ tık menüsünden **Engagement tools → Generate CSRF PoC** yolunu izle.
3. Burp Suite, seçilen isteği tetikleyecek HTML kodunu otomatik üretir (çerezler hariç; çünkü kurbanın tarayıcısı çerezleri otomatik ekler).
4. Gerekirse PoC ayarlarını (*options*) isteğin özelliklerine göre düzenle.
5. Üretilen HTML'i bir sayfaya yerleştirip hedef sitede oturumu açık bir tarayıcıda test ederek işlemin gerçekleşip gerçekleşmediğini doğrula.

### İlgili PortSwigger Labı
- **Apprentice:** [CSRF vulnerability with no defenses](https://portswigger.net/web-security/csrf/lab-no-defenses)

---

## 5. CSRF Exploit'i Nasıl İletilir? (*Delivery*)

CSRF saldırılarının iletim mekanizmaları temel olarak **Reflected XSS** ile aynıdır:
- Saldırgan zararlı HTML'i kendi kontrolündeki bir web sitesine koyar ve kurbanı bu bağlantıya tıklamaya ikna eder (e-posta, sosyal medya mesajı vb.).
- Alternatif olarak zararlı kod popüler bir sitedeki kullanıcı yorumu gibi bir alana yerleştirilebilir.

### GET Metodu ile Tek URL Üzerinden (Self-Contained) CSRF

Bazı basit CSRF zafiyetleri `GET` metodunu kabul eder. Bu durumda harici bir saldırgan sunucusuna bile gerek kalmadan doğrudan hedef alan adına yönelik tek bir URL kullanılabilir:

```html
<img src="https://vulnerable-website.com/email/change?email=pwned@evil-user.net">
```

- **Ek Okuma:** [XSS vs CSRF](https://portswigger.net/web-security/csrf/xss-vs-csrf)

---

## 6. CSRF'e Karşı Yaygın Savunmalar

Günümüzde CSRF zafiyetlerini tespit etmek ve test etmek çoğunlukla hedef uygulamanın, tarayıcının veya her ikisinin uyguladığı savunma mekanizmalarını anlamayı gerektirir:

| Savunma Mekanizması | Nasıl Çalışır? |
| --- | --- |
| **CSRF Tokens** | Sunucu tarafından üretilen benzersiz, gizli ve tahmin edilemez bir değer istemciyle paylaşılır. Hassas işlemler sırasında istemci doğru token'ı isteğe eklemek zorundadır. |
| **SameSite Cookies** | Çerezlerin başka sitelerden başlatılan isteklere hangi koşullarda ekleneceğini belirleyen tarayıcı güvenlik mekanizmasıdır. Chrome, 2021'den itibaren varsayılan olarak `SameSite=Lax` politikasını uygular. |
| **Referer-Based Validation** | Uygulama, HTTP `Referer` başlığını kontrol ederek isteğin kendi alan adından gelip gelmediğini doğrulamaya çalışır. Genellikle CSRF token doğrulamasına kıyasla daha zayıftır. |
