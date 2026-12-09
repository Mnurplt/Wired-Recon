# 06 — A05:2025 Injection

## 1. Tanım ve Önemi
* **Tanım:** Güvenilmeyen girdinin bir **interpreter** tarafından komut, sorgu veya aktif içerik olarak çalıştırılmasıdır.
* **Kapsam:** SQL, NoSQL, OS Command, ORM, LDAP, Expression Language, Template ve **XSS** gibi birçok injection türü bu kategori altında ele alınır.
* **Temel Tehlike:** Uygulamanın *"veri"* olarak aldığı içeriğin downstream sistem (veritabanı, shell, tarayıcı, template engine, LDAP, XML parser vb.) tarafından *"talimat"* olarak yorumlanmasıdır.

---

## 2. Kök Neden
* **Veri ile komutun birbirinden ayrılmamasıdır.**
* Kullanıcı girdisi **string concatenation** (metin birleştirme) ile doğrudan sorguya, komuta, template'e veya HTML çıktısına eklendiğinde, interpreter girdinin bir kısmını çalıştırılabilir yapı olarak algılar.

---

## 3. SQL Injection Örneği

### Savunmasız Sorgu
```python
query = "SELECT * FROM accounts WHERE customer_id = '" + request.args["id"] + "'"
rows = db.execute(query)
```

### Saldırı İsteği
```http
GET /accounts?id=' OR '1'='1 HTTP/1.1
Host: vulnerable-app.example
Cookie: session=user_session
```
*Payload sorgu mantığını değiştirerek yetkisiz kayıtların dönmesine yol açar.*

### Savunmalı (Parametreli) Yaklaşım
```python
query = "SELECT * FROM accounts WHERE customer_id = ?"
rows = db.execute(query, [request.args["id"]])
```

---

## 4. OS Command Injection Örneği

### Savunmasız Kod
```python
domain = request.args["domain"]
os.system("nslookup " + domain)
```

### Saldırı İsteği
```http
GET /lookup?domain=example.com;id HTTP/1.1
Host: vulnerable-app.example
```

### Savunmalı Yaklaşım
Shell'e string vermek yerine **allowlist doğrulaması** ve **argüman listesi** (`shell=False`) kullanılır:
```python
domain = validate_domain(request.args["domain"])
subprocess.run(["nslookup", domain], shell=False, check=True)
```

---

## 5. XSS de Bir Injection Türüdür
XSS, tarayıcının **HTML/JavaScript interpreter** olarak istismar edilmesidir. Kullanıcı girdisi **context-aware encoding** yapılmadan HTML'e yazılırsa tarayıcı bunu script olarak çalıştırır.

* **Savunmasız çıktı:**
  ```html
  <p>Search result for: <script>alert(1)</script></p>
  ```
* **Savunmalı çıktı:**
  ```html
  <p>Search result for: &lt;script&gt;alert(1)&lt;/script&gt;</p>
  ```

---

## 6. Tespit (Detection) Yaklaşımı
Tek bir payload ile test yapmak yetersizdir; girdinin hangi interpreter'a gittiği analiz edilmelidir:
1. SQL hata mesajı veya response farkı
2. Time-based gecikme (blind timing)
3. Boolean tabanlı response farkı
4. Command output veya zamanlama farkı
5. HTML context değişimi (DOM/reflected/stored)
6. Template engine hataları
7. LDAP filter davranışı
8. JSON veya XML parser hataları

---

## 7. Savunma Kontrolleri
* **Parametreli API:** Sorgu ve komutlarda her zaman parametreli/hazır ifadeler (*prepared statements*) kullan.
* **Shell Birleştirmeyi Bırak:** Shell string concatenation yapma (`shell=False` + argüman listesi).
* **Context-Aware Output Encoding:** Çıktıyı yazıldığı bağlama (HTML, attribute, JS, URL) göre encode et.
* **Positive Input Validation:** Beklenen formatı allowlist ile doğrula.
* **ORM ve Stored Procedure Dikkat:** ORM kullansan bile dynamic query concatenation'dan kaçın; stored procedure içinde dynamic SQL oluştururken mutlaka parametreleme yap.
* **CI/CD Güvenlik Testleri:** **SAST, DAST, IAST ve fuzzing** adımlarını pipeline'a ekle.

> **Özet Kural:** Blacklist tabanlı karakter engelleme tek başına güvenilir değildir. Asıl hedef, **verinin interpreter tarafından yapı/komut olarak yorumlanmasını kesin biçimde engellemektir.**
