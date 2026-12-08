# 3. CSRF Token Doğrulamasını Atlatma (Bypassing CSRF Token Validation)

> **Tek cümlede özet:** CSRF token'ları doğru uygulandığında güçlü bir koruma sağlar; ancak doğrulamanın HTTP metoduna, parametrenin varlığına veya oturumdan bağımsız çerezlere bağlanması gibi mantık hataları saldırganların bu savunmayı atlatmasına yol açar.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - CSRF token'ının ne olduğunu ve formlarda/isteklerde nasıl iletildiğini,
> - En yaygın 5 CSRF token doğrulama hatasını ve bunların neden zafiyet oluşturduğunu,
> - Double Submit Cookie yaklaşımının sınırlarını ve alt alan adı (subdomain) üzerinden çerez yerleştirme riskini.

**Kaynak:** PortSwigger Web Security Academy — [Bypassing CSRF token validation](https://portswigger.net/web-security/csrf/bypassing-token-validation)

---

## 1. CSRF Token Nedir?

**CSRF token**, sunucu tarafındaki uygulama tarafından üretilen ve istemciyle paylaşılan **benzersiz, gizli ve tahmin edilemez** bir değerdir. İstemci hassas bir işlem (ör. form gönderimi) yapmak istediğinde doğru CSRF token'ını isteğe eklemek zorundadır; aksi hâlde sunucu işlemi reddeder.

En yaygın iletim yöntemi, token'ı HTML formu içinde gizli (*hidden*) parametre olarak göndermektir:

```html
<form name="change-email-form" action="/my-account/change-email" method="POST">
  <label>Email</label>
  <input required type="email" name="email" value="example@normal-website.com">
  <input required type="hidden" name="csrf" value="50FaWgdOhi9M9wyna8taR1k3ODOR8d6u">
  <button class="button" type="submit">Update email</button>
</form>
```

Bu form gönderildiğinde oluşan HTTP isteği:

```http
POST /my-account/change-email HTTP/1.1
Host: normal-website.com
Content-Length: 70
Content-Type: application/x-www-form-urlencoded

csrf=50FaWgdOhi9M9wyna8taR1k3ODOR8d6u&email=example@normal-website.com
```

> [!NOTE]
> CSRF token'ları yalnızca `POST` gövdesindeki gizli parametrelerle değil, bazı uygulamalarda **HTTP başlıkları (headers)** üzerinden de iletilebilir. Token'ın iletim biçimi mekanizmanın genel güvenliğini doğrudan etkiler ([How to prevent CSRF vulnerabilities](https://portswigger.net/web-security/csrf/preventing)).

---

## 2. CSRF Token Doğrulamasındaki Yaygın Hatalar

| # | Zafiyet Türü | Temel Hata | Atlatma (Bypass) Mantığı |
| :---: | --- | --- | --- |
| **1** | **İstek metoduna bağlı doğrulama** | Yalnızca `POST` isteklerinde token kontrol edilir, `GET` atlanır. | İstek metodunu `POST`'tan `GET`'e çevirmek. |
| **2** | **Token varlığına bağlı doğrulama** | Token parametresi varsa doğrulanır, yoksa kontrol atlanır. | Token parametresini (değeriyle birlikte tamamen) istekten kaldırmak. |
| **3** | **Oturuma bağlı olmayan token** | Token kullanıcı oturumuna değil global bir havuza bağlıdır. | Saldırganın kendi hesabından aldığı geçerli token'ı kurbanın isteğinde kullanması. |
| **4** | **Oturum dışı bir çereze bağlı token** | Token `session` yerine ayrı bir çereze (ör. `csrfKey`) bağlıdır. | Çerez yerleştirme (*cookie-setting*) davranışıyla kendi `csrfKey` çerezini kurbana set edip kendi token'ını göndermek. |
| **5** | **Çerezde birebir kopyalanan token (Double Submit)** | Sunucu durum tutmaz; yalnızca çerezdeki token ile parametredeki token eşleşmesini kontrol eder. | Saldırganın uydurduğu bir token'ı çerez olarak kurbana yerleştirip aynı değeri istek parametresinde göndermesi. |

---

### 2.1. Doğrulamanın İstek Metoduna Bağlı Olması

Bazı uygulamalar `POST` isteklerinde CSRF token'ını doğru biçimde denetler ancak `GET` metodu kullanıldığında doğrulamayı atlar. Saldırgan isteği `GET` metoduna çevirerek korumayı atlatabilir:

```http
GET /email/change?email=pwned@evil-user.net HTTP/1.1
Host: vulnerable-website.com
Cookie: session=2yQIDcpia41WrATfjPqvm9tOkDvkMvLm
```

- **Lab (Practitioner):** [CSRF where token validation depends on request method](https://portswigger.net/web-security/csrf/bypassing-token-validation/lab-token-validation-depends-on-request-method)

---

### 2.2. Doğrulamanın Token'ın Varlığına Bağlı Olması

Bazı uygulamalar token parametresi istekte mevcutsa doğrulama yapar, ancak parametre tamamen çıkarıldığında doğrulamayı atlar. Bu durumda saldırgan yalnızca değeri silmek yerine **token parametresinin tamamını** istekten kaldırır:

```http
POST /email/change HTTP/1.1
Host: vulnerable-website.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 25
Cookie: session=2yQIDcpia41WrATfjPqvm9tOkDvkMvLm

email=pwned@evil-user.net
```

- **Lab (Practitioner):** [CSRF where token validation depends on token being present](https://portswigger.net/web-security/csrf/bypassing-token-validation/lab-token-validation-depends-on-token-being-present)

---

### 2.3. CSRF Token'ının Kullanıcı Oturumuna Bağlı Olmaması

Uygulama, gönderilen token'ın isteği yapan kullanıcının oturumuna ait olup olmadığını kontrol etmeyip yalnızca ürettiği **genel (global) token havuzunda** bulunup bulunmadığına bakıyorsa:
1. Saldırgan kendi hesabıyla giriş yaparak geçerli bir CSRF token'ı alır.
2. Bu token'ı kurbanın tarayıcısında çalıştıracağı CSRF PoC içine yerleştirir.
3. Sunucu token'ı havuzda geçerli gördüğü için işlemi kurbanın oturumu üzerinde gerçekleştirir.

- **Lab (Practitioner):** [CSRF where token is not tied to user session](https://portswigger.net/web-security/csrf/bypassing-token-validation/lab-token-not-tied-to-user-session)

---

### 2.4. CSRF Token'ının Oturum Dışı Bir Çereze Bağlı Olması

Bazı uygulamalarda oturum yönetimi ve CSRF koruması birbiriyle entegre olmayan iki ayrı çerçeve (*framework*) tarafından yürütülür. Bu durumda CSRF token'ı `session` çerezi yerine `csrfKey` gibi ayrı bir çereze bağlanır:

```http
POST /email/change HTTP/1.1
Host: vulnerable-website.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 68
Cookie: session=pSJYSScWKpmC60LpFOAHKixuFuM4uXWF; csrfKey=rZHCnSzEp8dbI6atzagGoSYyqJqTz5dv

csrf=RhV7yQDO0xcq9gLEah2WVbmuFqyOq7tY&email=wiener@normal-user.com
```

Eğer hedef sitede saldırganın kurbanın tarayıcısına bir çerez yazabilmesini sağlayan herhangi bir davranış (ör. HTTP Header Injection / CRLF veya kontrol edilen bir `Set-Cookie` uç noktası) varsa:
1. Saldırgan kendi hesabından geçerli bir `csrfKey` çerezi ve eşleşen `csrf` token'ı alır.
2. Çerez yazma davranışını kullanarak kendi `csrfKey` çerezini kurbanın tarayıcısına yerleştirir.
3. Kendi `csrf` token'ını içeren CSRF isteğini kurbana gönderir.

> [!IMPORTANT]
> **Alt alan adı (Subdomain) riski:** Çerez yerleştirme davranışının doğrudan zafiyetli uygulamada olması gerekmez. Aynı ana DNS alan adı altındaki başka bir uygulama (ör. `staging.demo.normal-website.com`), uygun `Domain` kapsamına sahip bir çerezi `secure.normal-website.com` için kurbanın tarayıcısına yerleştirmekte kullanılabilir.

- **Lab (Practitioner):** [CSRF where token is tied to non-session cookie](https://portswigger.net/web-security/csrf/bypassing-token-validation/lab-token-tied-to-non-session-cookie)

---

### 2.5. CSRF Token'ının Çerezde Birebir Kopyalanması (*Double Submit Cookie*)

Sunucu tarafında durum (*state*) tutmamak için bazı uygulamalar token'ı hem çerezde hem de istek parametresinde aynı değer olarak taşır ve doğrulamada yalnızca bu iki değerin eşit olup olmadığına bakar:

```http
POST /email/change HTTP/1.1
Host: vulnerable-website.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 68
Cookie: session=1DQGdzYbOJQzLP7460tfyiv3do7MjyPw; csrf=R8ov2YBfTYmzFyjit8o2hKBuoIjXXVpa

csrf=R8ov2YBfTYmzFyjit8o2hKBuoIjXXVpa&email=wiener@normal-user.com
```

Eğer uygulamada (veya aynı DNS alan adı altındaki bir alt alan adında) çerez yerleştirme işlevi varsa saldırganın kendi hesabından geçerli bir token almasına bile gerek yoktur:
1. İstenen formata uygun rastgele bir token değeri uydurur.
2. Çerez yerleştirme davranışıyla bu değeri kurbanın tarayıcısına `csrf` çerezi olarak yazar.
3. Aynı uydurma değeri form parametresi olarak içeren CSRF saldırısını tetikler.
