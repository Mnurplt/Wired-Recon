# SQLMap Ders Notları

## 1. Giriş ve Temel Kavram

SQLMap, siber güvenlik uzmanlarının web uygulamalarında SQL enjeksiyon açıklarını tespit edip değerlendirmesine olanak tanıyan açık kaynaklı bir araçtır.

**SQL enjeksiyonu**; uygulamanın aldığı kullanıcı girdisinin SQL sorgularına güvenli biçimde ayrılmaması sonucu saldırgan girdisinin sorgu mantığını değiştirmesidir. Bu durum, veritabanına yetkisiz erişim veya veri değişikliği gibi ciddi güvenlik sonuçları doğurabilir.

SQLMap, bu zafiyetlerin sınanmasını otomatikleştirmek için tasarlanmıştır. Bir savunma ve güvenlik değerlendirmesi bağlamında amacı; riskli girdileri, sorgu davranışını ve veritabanı yapılandırmalarını güvenli ve izlenen testlerde incelemektir.

Bağlantı: [https://github.com/sqlmapproject/sqlmap](https://github.com/sqlmapproject/sqlmap)

> **Etik kullanım çerçevesi:** SQLMap'i yalnızca sahip olduğunuz sistemlerde, açıkça izin verilen lab ortamlarında veya yazılı yetkiyle verilen hedeflerde kullanın. Gerçek hedeflerde veri çıkarma, kalıcı değişiklik yapma veya işletim sistemine erişim amacıyla adım adım istismar teknikleri uygulanmamalıdır.

### Kısa öğrenme notu

- SQL enjeksiyonu bir veri tabanı hatası değil, uygulama ve sorgu katmanındaki güvenlik açığıdır.
- Kullanıcı girdisi veritabanı sorgusuna eklenmeden önce güvenli biçimde ayrıştırılmalı ve parametrelenmelidir.
- SQLMap bir teşhis ve test aracıdır; onu kullanmak, sınanan sistemde yetki veya izin sağladığı anlamına gelmez.

## 2. Desteklenen Veritabanı Ortamları

SQLMap çok çeşitli veritabanı yönetim sistemlerinde çalışabilir. Notlarda belirtilen önemli örnekler şunlardır:

- MySQL
- Oracle
- PostgreSQL
- Microsoft SQL Server
- SQLite
- DB2
- Firebird
- Microsoft Access
- Sybase

SQLMap kullanılan veritabanı sistemini tespit etmeye çalışır. Desteklenen sürüm ve doğrudan bağlantı özelliklerinin çalışması, Python sürücülerine ve hedef ortamın yapılandırılmasına bağlıdır.

### Kısa öğrenme notu

- Veri tabanı desteği, araçta tanınan sistemlerin listelenmesinden bağımsız olarak sürücü ve erişim şartlarını da içerir.
- Hedefe bağlı olarak değişen Python paketleri, SQLMap'in yalnızca doğrudan veritabanı bağlantılarında geçerli olabilir.

## 3. Temel Özellikler

### Tespit ve Değerlendirme

- **Çoklu veritabanı desteği:** Farklı SQL tabanlı sistemlerde kullanılması amaçlanır.
- **Veritabanı otomatik tespiti:** Kullanılan veritabanı sistemini davranış ve yanıt özelliklerine göre belirlemeye çalışır.
- **SQL enjeksiyon teknikleri:** Boolean-based blind, time-based blind, error-based, UNION query ve stacked queries gibi yöntemleri kapsar.
- **Detaylı veritabanı bilgisi:** Sınama yetkileri çerçevesinde veritabanı yapısı, kullanıcı hakları ve sistem verilerine ilişkin bilgi toplayabilme.
- **Proxy desteği:** HTTP ve SOCKS proxy üzerinden bağlantı kurulabilir.

### Operasyonel Yetenekler

- **Veri inceleme:** İzin verilen lablarda tablolar, sütunlar ve verilerin yapısını incelemeye yardımcı olur.
- **Otomasyon:** Komut dosyaları ve API ile güvenlik değerlendirmeleri tekrarlanabilir hâle getirilebilir.
- **Komut satırı arayüzü:** Seçenekleri ve çalışma biçimini denetlemek için kullanılır.
- **Ek işlem özellikleri:** Dosya erişimi veya işletim sistemi komutu yürütme gibi işlevler bulunduğundan, yalnızca izni olan sistemlerde ve güvenlik laboratuvarlarında kullanılmalıdır.

### Kısa öğrenme notu

- Boolean, time ve error based yöntemler; uygulamanın sorgu davranışını farklı biçimde yansıtmasına dayanır.
- Bir istekten veri çıkarılması değil, önce enjeksiyonun varlığının ve etkisinin güvenli biçimde kanıtlanması önceliklidir.

## 4. SQLMap Entegrasyonları

SQLMap başka güvenlik araçlarının ürettiği veya yakaladığı veriyle kullanılabilir:

- **Burp Suite ve OWASP ZAP:** Proxy üzerinden yakalanan isteği dosyaya kaydedip `-r` parametresiyle SQLMap'e aktarabilirsiniz.
- **WebScarab:** Proxy kayıtları `-l` parametresiyle okunabilir.
- **Metasploit Framework:** Bazı gelişmiş işletim sistemi erişim özellikleri, Metasploit ve bağlı bileşenleriyle ilişkilendirilebilir.
- **Tor ve proxy'ler:** İstekler `--proxy` ile HTTP/SOCKS proxy üzerinden veya `--tor` ile Tor ağı üzerinden yönlendirilebilir.
- **SQLMap API:** `sqlmapapi.py`, SQLMap'i REST API sunucusu olarak çalıştırır ve tarama yönetimini başka araçlara açabilir.

### Kısa öğrenme notu

- Entegrasyon, araçlar arası veri aktarımını kolaylaştırır; hedef üzerinde uygulanacak işlemlerin yetki sınırlarını değiştirmez.
- Proxy veya API kullanımı loglama, ağ erişimi ve gizlilik açısından ayrıca değerlendirilmelidir.

## 5. Bağımlılıklar ve Kurulum Hazırlığı

SQLMap Python ile geliştirilmiş dinamik ve nesne yönelimli bir araçtır. Python'un `2.6`, `2.7` veya `3.x` sürümleri notlarda belirtilen destek kapsamı içindedir.

Gelişmiş özellikler için ek bileşenler gerekebilir:

- **Metasploit Framework:** Notlarda `3.5` veya daha yeni sürümün gerektiği belirtilmiştir.
- **Impacket:** ICMP tünellemesi gibi belirli gelişmiş tekniklerde kullanılabilir.
- **Veritabanı sürücüleri:** DB2, Firebird, Microsoft Access, Microsoft SQL Server, MySQL, Oracle, PostgreSQL, SQLite ve Sybase için ilgili Python paketleri gereklidir.
- **NTLM kimlik doğrulaması:** Hedef uygulama NTLM kullanıyorsa `python-ntlm` gibi ek paketler gerekebilir.
- **Windows terminal özellikleri:** SQL ve işletim sistemi kabuklarında tamamlama ve geçmiş özellikleri için `PyReadline` kullanılabilir.

### Yaygın Bağımlılıklar

- DB2: `ibm-db`
- Firebird: `kinterbasdb`
- Microsoft Access: `pyodbc`
- Microsoft SQL Server: `pymssql`
- MySQL: `pymysql`
- Oracle: `cx_Oracle`
- PostgreSQL: `psycopg2`
- SQLite: `pysqlite2`
- Sybase: `pymssql`

## 6. Kurulum ve Güncelleme Komutları

SQLMap'i Git deposundan kurmak için:

```text
git clone --depth 1 https://github.com/sqlmapproject/sqlmap.git sqlmap-dev
```

SQLMap'i güncellemek için:

```text
python sqlmap.py --update
```

Genel komut satırı biçimi:

```text
python sqlmap.py [options]
```

### Kısa öğrenme notu

- Kurulumdan önce Python sürümü, işletim sistemi ve hedef veri tabanı sürücüsü uyumluluğu kontrol edilmelidir.
- Güncelleme komutu aracı güncel sürümüne getirir; labdaki davranışların yeniden üretilebilir olması için sürümün kaydedilmesi önerilir.

## 7. Güvenli Çalışma Kontrol Listesi

- Yalnızca yazılı izni olan veya laboratuvar kapsamındaki hedeflerde çalışın.
- Uygulama sahibinin belirlediği veri kullanım ve saklama kurallarına uyun.
- Test sırasında en küçük gerekli sorgu kapsamıyla ilerleyin.
- Üretilen kayıtları ve raporları yalnızca yetkili analiz için saklayın.
- Veri çıkarma, kalıcı yetenek oluşturma veya işletim sistemi erişimi hedeflemeyen doğrulama adımları tercih edin.

## 8. SQL Temelleri

SQLMap aracını öğrenmeye başlamadan önce SQL ve SQL enjeksiyonu kavramlarının temelini kavramak gerekir. Bu bölüm SQL temellerini kısa ve anlaşılır biçimde özetler.

### SQL ve Veritabanı İlişkisi

SQL (Structured Query Language), veritabanlarıyla etkileşim kurmak için kullanılan standart bir dilidir. Veri eklemek, güncellemek, silmek ve sorgulamak için kullanılır. SQL temellerini öğrenmek, veritabanı yönetimini ve SQL ile ilgili güvenlik açıklarını anlamak için önemlidir.

Bir veritabanı, ilişkili veri tablolarından oluşan bir yapıdır. Her tablo, sütunlar ve satırlar şeklinde düzenlenmiş verileri saklar.

### Sütunlar ve Satırlar

- **Sütun**, tabloda saklanan bir veri türünün veya özelliğinin adıdır. Örneğin `name`, `age`, `address` veya `phone` sütunları kullanılabilir.
- **Satır**, sütunlarda tanımlanan verilere göre düzenlenmiş tek bir kayıt veya veri öğesidir.

Örneğin `users` tablosunda her satır bir kullanıcıyı, tablodaki sütunlar ise kullanıcıya ait özellikleri temsil edebilir.

### Temel SQL Komutları

- **SELECT:** Belirli verileri sorgular. `SELECT * FROM users;` sorgusu `users` tablosundaki tüm kayıtları getirir.
- **INSERT:** Tabloya yeni bir satır ekler. `INSERT INTO users (name, age) VALUES ('Ahmet', 30);`
- **UPDATE:** Var olan kayıtları günceller. `UPDATE users SET age = 34 WHERE name = 'Ahmet';`
- **DELETE:** Belirtilen kayıtları siler. `DELETE FROM users WHERE name = 'Ahmet';`

Bu örnekler eğitim ve lab ortamında kullanılmak üzere verilmiştir. Gerçek sistemlerde `UPDATE` ve `DELETE` işlemleri veri kaybına neden olabileceğinden yalnızca yazılı izinle ve kontrollü şekilde uygulanmalıdır.

### WHERE Koşulu

`WHERE`, sorgunun hangi satırlar üzerinde işlem yapacağını belirleyen koşulu tanımlar.

```sql
SELECT * FROM users WHERE age > 25;
```

Bu sorgu `users` tablosundan yaşı 25'ten büyük kullanıcıları listeler.

### Anahtarlar

- **Birincil Anahtar (Primary Key):** Bir tablo içindeki her kaydı benzersiz biçimde tanımlar. Veri bütünlüğünü korumak için kullanılır.
- **Yabancı Anahtar (Foreign Key):** İki tablo arasında ilişki kurar. Bir tablonun sütununu başka bir tablonun birincil anahtarına bağlar.

### SQL ve Güvenlik İlişkisi

SQL bilgisi, özellikle SQL enjeksiyonu güvenlik zafiyetini anlamak için önemlidir. SQL enjeksiyonunda uygulama girdisi SQL sorgusuna güvenli biçimde ayrıştırılmadan eklenebilir ve sorgunun davranışı değiştirebilir.

SQL temelleri bu zafiyetleri incelerken şunların anlaşılmasını sağlar:

- Hangi verilerin tabloda tutulduğunu,
- Sorguların hangi satırları seçtiğini,
- Kullanıcı girdisinin sorgu mantığını nasıl etkileyebileceğini,
- Parametreleme ve sorgu ayrıştırmanın neden önemli olduğunu.

> **Lab kullanımı:** Aşağıdaki SQL komutlarını yalnızca oluşturduğunuz veya açıkça test izni verilen yerel ve kapalı ortamlarda kullanın. Gerçek sistemlerde veri ekleme, güncelleme veya silme işlemleriyle veri bütünlüğünü bozmayın.

## 9. SQLMap Temel Kullanımı

SQLMap, web uygulamalarındaki HTTP isteklerini analiz ederek SQL enjeksiyonu olabilecek davranışları belirlemeye yardımcı olur. Temel kullanımda amaç öncelikle; hedef istek yapısını anlamak, test kapsamını sınırlamak ve olası bulguları güvenli biçimde doğrulamaktır.

> **Sınır:** Bu bölüm çalışma ve değerlendirme kavramlarını açıklar. Çalıştırılabilir tarama komutları, gerçek sömürü yükleri, veri çıkarma adımları veya işletim sistemi kabuğu seçenekleri verilmez. Bunlar yalnızca yazılı yetki, izole laboratuvar ve izinli test kapsamıyla ele alınmalıdır.

### Yardım Menüsüne Bakış

SQLMap'in yardım menüsü seçenekleri konulara göre gruplandırır. Araçta bulunabilen başlıca bölümler:

- **Genel kullanım:** Araç sürümü, yardım görüntüleme ve çalışma profilini ilgilendirir.
- **Hedef tanımlama:** Test edilecek isteğin URL, istekteki parametreler veya kayıtlı HTTP isteği üzerinden belirtilmesini sağlar.
- **İstek düzenleme:** GET, POST, çerez ve özel başlık bilgilerini tanımlamayı ve isteğin yönlendirilmesini kapsar.
- **Taramayı sınırlama:** Test edilecek parametreleri, risk ve kapsam düzeylerini belirler.
- **Tespit ve teknikler:** Kullanılabilecek SQL enjeksiyon tekniklerini ve algılama davranışını kontrol eder.
- **Çıktı ve oturum:** Sonuçların raporlanmasını, ayrıntı seviyesini ve kayıtların tutulmasını ilgilendirir.

Komut satırında yardım, seçenek adlarını ve kısa açıklamalarını görüntülemek için kullanılır. Ayrıntılı kullanımdan önce sürümün belgeleri ve lab ortamındaki test davranışı kontrol edilmelidir.

### Temel Parametreler

Bu başlıklar, seçenekleri çalıştırmaya yönelik değil, araçtaki temel kavramları anlamaya yöneliktir:

- **Hedef gösterimi:** Uygulama isteğine ait adresin veya yakalanmış HTTP isteğinin kaynağı belirtilir.
- **Veri alanı:** POST gövdesindeki alanları temsil eder ve hangi girdilerin inceleneceğini düzenlemeye yardımcı olabilir.
- **Çerez bilgisi:** Oturum bağlamını temsil eder; labda yalnızca test hesabına ait çerezler kullanılmalıdır.
- **İstek dosyası:** Proxy tarafından kaydedilmiş bir HTTP isteğini SQLMap'e aktarır.
- **Parametre seçimi:** Uygulamadaki yalnızca belirli adı taşıyan alanların inceleme kapsamına alınmasını sağlar.
- **Tarama derinliği:** İsteklerin kaç aşamada ve ne ölçüde inceleneceğini belirleyen yapılandırmadır.
- **Risk ve teknik kontrolleri:** Test davranışının olası yan etkilerini ve kullanılabilecek tespit yöntemlerini etkileyebilir. Gerçek sistemlerde düşük etkili, izlenen ve yazılı onaylı kullanım tercih edilmelidir.
- **Çıktı ve kayıt:** Bulguların, HTTP yanıtlarının veya çalışma bilgilerinin raporlanmasını düzenler.

### Kısa öğrenme notu

- Parametrelerin amacı, hedefe ne kadar veri gönderileceğini değil; hangi uygulama girdisinin güvenli biçimde değerlendirileceğini tanımlamaktır.
- Kapsamı dar tutmak, gereksiz isteği ve log gürültüsünü azaltır.
- Oturum çerezleri, kimlik bilgileri veya özel başlıklar hassas verilerdir; lab dışında saklanmamalı ve paylaşılmamalıdır.

## GET ve POST İsteklerinde Temel Bakış

### GET İstekleri

GET isteklerinde girdiler URL üzerinde veya sorgu dizgesi içinde bulunabilir. Taramada amaç; uygulamanın bu girdilere ait parametrelerin veritabanı sorgusunda güvenli biçimde ayrıştırılıp ayrıştırılmadığını gözlemlemektir.

Değerlendirme sırasında dikkat edilmesi gerekenler:

- Parametre adı ve beklenen veri türü,
- Geçersiz, eksik veya beklenmeyen değerlerle oluşan yanıt farkı,
- Uygulamanın hata mesajı, yeniden yönlendirme veya yanıt süresiyle nasıl tepki verdiği,
- Aynı isteğin tekrarlanabilir ve ölçülebilir biçimde sonuç üretmesi.

### POST İstekleri

POST isteklerinde girdiler URL yerine genellikle isteğin gövdesinde bulunur. HTML formları, JSON gövdeleri veya uygulama içi API istekleri farklı veri biçimleri taşıyabilir.

Değerlendirme sırasında:

- Gönderilen alanların isimleri ve veri türleri,
- Kimlik doğrulama veya oturum bağlamı,
- Proxy kaydı içindeki başlıklar ve gövde,
- Uygulama sunucusunun POST girdisini nasıl işlediği incelenmelidir.

### Kısa öğrenme notu

- İstek yöntemini yalnızca komut satırında değiştirmek yeterli değildir; uygulamanın beklediği veri biçimi de korunmalıdır.
- POST gövdesinde hassas veya kişisel veri varsa labda sentetik örnekler kullanılmalıdır.
- Bir bulgu doğrulamadan önce benzer girdilerle tekrarlanabilir yanıt farkı ve mantıklı bir açıklama aranmalıdır.

## Örnek Çıktıların Savunma Odaklı Analizi

Gerçek SQLMap çıktıları sürüme, HTTP isteğine ve uygulama davranışına göre değişebilir. Çıktıda sık görülebilecek bilgi türleri aşağıdaki gibi yorumlanabilir:

### Sınama Parametresinin Belirlenmesi

Çıktı belirli bir parametrenin incelendiğini gösterebilir. Bunun anlamı; uygulamanın bu parametreyi veritabanı sorgusuyla ilişkilendirme ihtimali bulunduğudur. Kesin bir bulgu için yineleme, yanıt farkı ve test kapsamı birlikte değerlendirilmelidir.

### Erişilebilirlik veya Zafiyet İpucu

Çıktıda "vulnerable", enjeksiyon tekniği veya HTTP yanıt farkı gibi ifadeler görülebilir. Bunlar alarm seviyesini artırsa da tek başına kanıt değildir. Yanıtın beklenen uygulama hatası mı yoksa güvenlik açığına ait davranış mı olduğu doğrulanmalıdır.

### Olası DBMS Tespiti

Çıktıda MySQL, PostgreSQL, Microsoft SQL Server veya başka bir DBMS adı görülebilir. Bu bilgi:

- Uygulamayı destekleyen veritabanı teknolojisine dair ipucu,
- Güvenlik kayıtlarının ve sürüm düzeltmelerinin incelenmesi gereken alan,
- Kimlik doğrulama, ayrıcalık ve hata ayarlarının denetlenmesi gereken sistem

olarak ele alınmalıdır.

### HTTP Hata Kodları

- **4xx:** Kimlik doğrulama, yetkisiz erişim, istek biçimi veya oran sınırlaması gibi sorunlara işaret edebilir.
- **5xx:** Uygulama veya veritabanı katmanında beklenmeyen hata ihtimaline işaret edebilir.
- **Farklı yanıt uzunluğu veya süresi:** İçerik, hata yolu veya sorgu çalışmasıyla ilgili değişiklik olabilir.

Tek bir hata kodu SQL enjeksiyonunu doğrulamaz. Uygulama logları, veri tabanı logları ve tekrarlanan test sonuçları birlikte incelenmelidir.

### Oran Sınırlaması

Birden fazla test isteği durumunda uygulama veya ağ katmanı istekleri sınırlandırabilir. Bu durumda:

- İstek yoğunluğu azaltılmalıdır.
- HTTP 429 gibi yanıtlar ve tekrar deneme başlıkları incelenmelidir.
- Test planı durdurulmalı veya lab yöneticisiyle koordineli yürütülmelidir.
- Gerçek üretim sistemlerinde daha geniş tarama yerine yetki verilen kapsamın dışına çıkılmamalıdır.

## Çıktılardan Savunma Çıkarımı

SQLMap benzeri araçlardan alınan bulguların, uygulama güvenlik çalışmasına dönüştürülmesinde şu adımlar önerilir:

1. Veri tabanına ulaşan uygulama parametrelerini ve sorguları listelemek.
2. Parametrelerin SQL komutlarında parametreli sorgularla ayrıştırıldığını doğrulamak.
3. Hata mesajlarının iç sistem ayrıntısı göstermesini engellemek.
4. En az ayrıcalık ilkesini uygulamak.
5. Kimlik doğrulama, oturum yönetimi ve rol kontrollerini gözden geçirmek.
6. Güvenlik loglarında sıra dışı sorgu modellerini, hata artışlarını ve hızlı tekrarları izlemek.

### Kısa öğrenme notu

- Bir araç çıktısı savunma raporunun başlangıç noktasıdır; sonuç tek başına kesinlik taşımaz.
- Bulgular etkilenmiş parametre, tekrar üretilen test koşulu, uygulama ve veritabanı loglarıyla birlikte kayıt altına alınmalıdır.
- Amaç veri çıkarma değil; zafiyetin nedenini belirleyip düzeltmek ve tekrarını önlemektir.

## 10. Bilgi Toplama ve Gizlilik Riskleri

SQL enjeksiyonu değerlendirmelerinde araçlar, zafiyetin etkisini göstermek amacıyla veritabanı kullanıcılarını, veritabanı ve tablo adlarını, sütun envanterini veya sunucu düzeyindeki bilgileri inceleyebilir. Bu bölümde bu işlemlerin hangi tür riskleri doğurduğu, savunma açısından nasıl ele alınması gerektiği açıklanır.

> **Güvenlik sınırı:** Bu bölüm çalıştırılabilir SQLMap komutları, payload'lar, gerçek kullanıcı/parola/hash örnekleri, veri dökme adımları, sunucudan dosya okuma veya kabuk seçenekleri sunmaz. Bu tür işlemler yalnızca yazılı onay, açık kapsam, izole laboratuvar ve uygulama sahibinin denetimiyle değerlendirilmelidir.

### Veritabanı Kullanıcı ve Kimlik Bilgisi İpuçları

Veritabanı kullanıcı adları ve kimlik doğrulama bilgileri, uygulamanın hangi hesaplarla çalıştığını ve veritabanı hesaplarının ayrıcalık seviyelerini ortaya çıkarabilir. Erişim kimliklerine ilişkin bilgi, parola yeniden kullanımı, zayıf kimlik doğrulama veya aşırı ayrıcalık risklerini gösterir.

Savunma açısından:

- Uygulama hesapları yalnızca gerekli tablo ve işlemlerle sınırlandırılmalıdır.
- Aynı kullanıcı hesabının birden fazla uygulamada kullanılmaması sağlanmalıdır.
- Kimlik bilgileri uygulama konfigürasyonunda gizli bilgi deposu veya güvenli ortam değişkenleriyle tutulmalıdır.
- Sistem veya şema adı gibi bilgiler bile raporda gereksiz yere açıkça paylaşılmamalıdır.

### Veritabanı ve Tablo Envanteri

Veritabanı adı, tablo ve sütun envanteri; uygulamanın veri modelini, kişisel verileri ve kritik iş süreçlerini ortaya çıkarabilir. Bu envanter, ayrıca veritabanı izinlerini ve veri sınıflandırmasını denetlemek için kullanılabilir.

Değerlendirmede kontrol edilmesi gerekenler:

- Uygulama hesabının salt okunur ve yazılabilir şemalara erişim sınırı,
- Hassas veri içeren tabloların erişim kontrolü,
- Üretim verileri yerine sentetik lab verilerinin kullanılması,
- Envanter çıktılarının yalnızca sınırlı ve doğrulama odaklı tutulması.

### Parola Hashleri ve Kimlik Doğrulama

Parola hashleri, kullanıcı hesaplarına ait kimlik doğrulama verilerini temsil eder. Bunların edinilmesi; sözlük saldırıları, kimlik tekrar kullanımı ve parola politikasının zayıf kalması risklerini artırabilir.

Savunma açısından:

- Güçlü, modern ve tek yönlü parola hashleme yöntemleri kullanılmalıdır.
- Tuz ve uygun maliyet parametreleri uygulanmalıdır.
- Hash değerleri loglara, raporlara veya eklere açık biçimde kaydedilmemelidir.
- Test bulgusunda gerçek hash yerine "hassas hash alanı bulundu" düzeyinde maskeleme kullanılmalıdır.

### Kayıt ve Veri Dökümü Riskleri

Veritabanındaki kayıtların dökülmesi, bulgu kanıtı olmanın ötesinde kişisel veri, oturum bilgisi, gizli anahtar veya ticari sır sızıntısı oluşturabilir.

Raporlama için savunma odaklı yöntemler:

- Gerçek kayıtlar yerine sentetik örnekler veya alan adları kullanılmalıdır.
- Ham veri yerine erişilen tablo türü ve kayıt sayısı özeti verilmelidir.
- Kişisel veriler, parolalar, e-posta adresleri ve oturum anahtarları maskeleme veya hashleme ile gizlenmelidir.
- Kanıt dosyaları izinli kişiyle sınırlı, şifreli ve silme politikası olan depolamada tutulmalıdır.

### Sunucudan Dosya Okuma ve Kabuk Yeteneği

Veritabanı uygulamasından sunucu dosyası okuma veya işletim sistemi kabuğu işlevi; SQL enjeksiyonunun veritabanı sınırını aşarak uygulama sunucusu ve ağ üzerinde daha geniş yetki elde etme riskini oluşturur. Bu durum, veri bütünlüğü ve gizliliğinin yanında kullanılabilirlik ve kurumsal erişim risklerini de doğurur.

Bu tür yetenekler değerlendirilirken:

- Kullanıcıların dosya ve işletim sistemi komutlarına erişimi en az ayrıcalık ilkesiyle sınırlandırılmalıdır.
- Veritabanı ve uygulama kullanıcılarının gereksiz işletim sistemi yetkileri kaldırılmalıdır.
- Web sunucusu dosya yolları, ortam değişkenleri ve kimlik bilgileri maskeleme ve izin denetiminde ele alınmalıdır.
- Labda bile yalnızca sentetik dosyalar ve kontrollü komutlar kullanılmalıdır.

### Yetki Sınırlandırma ve Test Kapsamı

Bilgi toplama testleri kapsamlı yetki verilerek değil, açık hedefler ve ölçülebilir sınırlar belirlenerek yapılmalıdır.

Her testte:

- Yazılı onay ve test zamanı kaydedilmelidir.
- Kullanılacak veritabanı, uygulama ve ağ alanları açıkça belirtilmelidir.
- Minimum veri erişimi ve minimum test süresi uygulanmalıdır.
- Üretim sistemi, gerçek müşteri verisi veya gerçek kimlik bilgileri kapsam dışı tutulmalıdır.
- Test durdurma koşulları önceden belirlenmelidir.

### Raporlama ve Gizli Veri Maskeleme

Savunma raporu; bulgunun etkisini açıklarken gizli verileri tekrar paylaşmamalıdır. Raporlamada:

- Kullanıcı adı yerine hesap türü,
- Veritabanı adı yerine veritabanı sınıfı,
- Kayıt içeriği yerine veri kategorisi,
- Parola hashleri yerine hashleme yöntemi,
- Dosya yolu yerine dosya türü veya yetki durumu kullanılabilir.

Örnek güvenli özet:

> İzin verilen labda doğrulanan bulgu, uygulama veritabanı hesabının düşük seviyeli kullanıcı ve şema bilgilerini almaya yetkili olabileceğini gösteriyor. Ham kullanıcı, hash veya kayıt dökümleri rapora eklenmedi.

### Kısa öğrenme notu

- Bilgi toplama başarısı, ek yetki veya gerçek veri çıkarma hakkını kanıtlamaz; bulgunun kapsamı ve etki sınırı değerlendirilmelidir.
- Envanter, hash ve kayıtlar saldırı hazırlığına dönüşebilecek hassas veriler olabilir.
- Savunma hedefi, gereksiz veri görünürlüğünü kaldırmak, ayrıcalığı azaltmak ve denetim izini güvenli tutmaktır.

## 11. Yaygın SQL Enjeksiyon Teknikleri

SQL enjeksiyonu teknikleri; uygulamanın kullanıcı girdisini veritabanı sorgusuna nasıl eklediğini ve oluşan sorgunun hatasını veya yanıt farkını nasıl yansıttığını inceleyen farklı sınıflandırmalardır. Bu bölümde teknikler yalnızca kavramsal düzeyde, savunma ve bulgu doğrulama odağıyla açıklanır.

> **Güvenlik sınırı:** Bu bölümde çalıştırılabilir SQLMap komutları, sözdizimi örnekleri, payload'lar, zaman gecikmesi ayarları, sütun sayısı testleri, DNS dışarı bağlantı kurulumları veya teknik bazlı sömürü adımları verilmez. Değerlendirmeler yalnızca yazılı onaylı, izole laboratuvarda ve tanımlı kapsamda yapılmalıdır.

### Boolean Tabanlı Teknikler

Boolean tabanlı yaklaşımlar, uygulamanın sorguya dayalı olarak iki farklı mantıksal sonucun yanıtını nasıl değiştirdiğini inceler. Bir durum uygulama içeriğini veya yönlendirmeyi değiştirebilirken, diğer durum farklı bir sayfa veya mesaj verebilir.

Savunma açısından:

- Kullanıcı girdisi doğrudan SQL mantığına eklenmemeli ve parametreli sorgular kullanılmalıdır.
- Yanıt farkı, hata farkı veya yönlendirme davranışı belirsiz tutulmalıdır.
- Uygulama her girdide tutarlı bir hata sayfası ve yanıt biçimi sunmalıdır.
- Test sonuçları tek yanıt farkına göre değil, tekrarlanabilir ve loglarla desteklenen bulgu olarak değerlendirilmelidir.

### Error Tabanlı Teknikler

Error tabanlı teknikler, veritabanı veya uygulama katmanının hata durumlarını yanıt içeriğinde gösterip göstermediğini inceler. Bu tekniklerde hata mesajı farkı, sorgunun nasıl işlendiğine ilişkin bilgi verebilir.

Savunma karşılıkları:

- Kullanıcıya ham SQL, veritabanı sürümü, sorgu veya yığın izi gösterilmemelidir.
- Genel hata sayfaları kullanılmalı, ayrıntılar yalnızca yetkili uygulama loglarında tutulmalıdır.
- Veritabanı sürücüsü hataları uygulama katmanından kullanıcıya taşınmamalıdır.
- Hata loglarında tekrarlanan enjeksiyon benzeri girdiler izlenebilir ancak ham kullanıcı verisi gereksiz saklanmamalıdır.

### UNION Tabanlı Teknikler

UNION tabanlı yaklaşım, uygulamanın sorgu sonucuyla başka bir sorgu sonucunun çıktısını birleştirme biçimini inceler. Sınıf olarak; uygulamanın beklediği sütun sayısı ve veri türüyle sorgu çıktısının nasıl uyum sağladığını etkiler.

Savunma açısından:

- Parametreli sorgular ve sabitlenen sorgu şablonları kullanılmalıdır.
- UNION veya benzeri sorgu varyasyonlarının uygulama yüzeyinde beklenmemesi sağlanmalıdır.
- Veritabanı hesapları, gereksiz şema ve tablo erişiminden korunmalıdır.
- Sorgu davranışı uygulama loglarında izlenerek beklenmeyen sonuç birleştirme denemeleri tespit edilmelidir.

### Stacked Query Tabanlı Teknikler

Stacked query, bir uygulama girdisinin tek sorgu yerine birden fazla sorgu ifadesine etkide bulunabilme ihtimalini ifade eder. Etki, veri işleme, sorgu sürücüsünün davranışı ve uygulamanın hangi SQL ifadelerini kabul ettiğiyle değişir.

Savunma karşılıkları:

- Çoklu ifade çalıştırmaya izin veren sürücü seçenekleri veya özel ifade ayrıştırma davranışları kullanılmamalıdır.
- Veritabanı kullanıcıları yalnızca gerekli tek işlem türleriyle sınırlandırılmalıdır.
- Çoklu sorguya neden olabilecek özel bağlayıcı veya gömme katmanları gözden geçirilmelidir.
- İsteklerde beklenmeyen birden fazla ifade girişimi loglanmalı ve test dışı durumlarda engellenmelidir.

### Time Tabanlı Teknikler

Time tabanlı teknikler, veritabanının uygulama yanıt süresini değiştiren koşullara bağlı olarak fark yaratıp yaratmadığını inceler. Bu tekniklerde sonuç, normal işlem süresiyle beklenmedik gecikme arasındaki tutarlılığa göre yorumlanır.

Savunma açısından:

- Veri tabanı sorgularında uzun süren işlemlerin zaman aşımı sınırları uygulanmalıdır.
- Uygulama ve veritabanı seviyelerinde eşik dışı gecikmeler izlenmelidir.
- Tekrarlanan veya yüksek oranlı bekleme benzeri istekler oran sınırlamasıyla sınırlandırılmalıdır.
- Ağ ve uygulama telemetrisi; olağan gecikmeden ayrışan yinelemeler için incelenmelidir.

### Inline veya Doğrudan Sorgu Bağlamlı Teknikler

Inline tekniği, kullanıcı girdisinin zaten çalışan bir SQL ifadesine doğrudan eklenmesi sonucunda sorgu bağlamının nasıl değişebileceğini ifade eder. Buradaki temel risk, sabitlenmemiş değerlerin sorgu sözdiziminin bir parçası hâline gelmesidir.

Savunma karşılıkları:

- Dinamik olarak SQL metni birleştirmek yerine parametreli sorgular kullanılmalıdır.
- Beyaz liste, veri türü doğrulaması ve beklenen değerler uygulanmalıdır.
- Sorgu oluşturma katmanı tek bir güvenli soyutlamaya indirgenmelidir.
- Dinamik sorgu kaynakları kod incelemesi ve güvenlik testlerinde öncelikli olarak incelenmelidir.

### OOB (Out-of-Band) Teknikler

OOB yaklaşımlar, veritabanının normal HTTP yanıtından bağımsız olarak ağ dışı bir kanal oluşturabileceği ihtimalini inceler. Bu teknik; DNS veya başka bir egress kanalının verilere veya hata sinyaline göre tetiklenebileceğini sorgular.

Savunma açısından:

- Veritabanı sunucularının gereksiz dışa ağ erişimi engellenmelidir.
- DNS ve diğer giden bağlantılar egress politikasıyla sınırlandırılmalıdır.
- Beklenmeyen dış sorgular DNS, proxy ve ağ loglarında izlenmelidir.
- Ağdan dışarı çıkış izni yalnızca açıkça gerekliyse verilmelidir.
- Bu tür testler izole lab dışında yapılmamalı ve dış DNS altyapısına veri gönderilmemelidir.

### Teknikleri Karşılaştırma

- **Boolean:** Yanıtın içerik veya yönlendirme farkını inceler.
- **Error:** Hata davranışı ve kullanıcıya yansıtılan ayrıntıları inceler.
- **UNION:** Sonuç birleştirme ve veri uyumu farklarını inceler.
- **Stacked:** Birden fazla SQL ifadeye kapı açılıp açılmadığını inceler.
- **Time:** Zaman yanıtındaki tutarlı ve tekrarlanabilir farkları inceler.
- **Inline:** Statik sorguya kullanıcı girdisinin mantık değiştiren biçimde eklenmesini inceler.
- **OOB:** Normal HTTP dışında ağ sinyali oluşup oluşmadığını inceler.

Bu sınıflandırmalar tek başına güvenlik açığı kanıtı değildir. Bulgu; istek yinelenebilirliği, beklenen uygulama davranışı, loglar, veritabanı sürümü ve test kapsamıyla birlikte değerlendirilmelidir.

### Genel Savunma Kontrol Listesi

- Parametreli sorgular ve güvenli veri bağlama kullanmak.
- Kullanıcıya ham SQL veya veritabanı hata ayrıntısı vermemek.
- Veritabanı hesaplarını en az ayrıcalıkla sınırlandırmak.
- Giden ağ ve DNS erişimini azaltmak ve izlemek.
- Sorgu zaman aşımı, hata oranı ve istek oranı limitleri uygulamak.
- Üretim verilerini ve gerçek kullanıcıları sınanmayıp sentetik lab verileriyle çalışmak.
- Yazılı yetki, açık kapsam ve durdurma koşullarıyla izole ortamda test yapmak.

### Kısa öğrenme notu

- Teknikler arasındaki fark, uygulamanın hatayı, yanıtı, zamanı veya ağ davranışını nasıl ortaya koyduğu ile ilgilidir.
- Sömürüye odaklanmak yerine parametreli sorgular, en az ayrıcalık ve izlemeyi önceliklendirmek kalıcı savunma sağlar.
- Birden fazla teknik aynı kök nedenden kaynaklanabilir; güvenli düzeltme SQL sınırını ve veri bağlama katmanını güçlendirmektir.

## 12. SQLMap Gelişmiş Özellikleri ve Güvenli Test Hijyeni

SQLMap'in gelişmiş özellikleri, isteği yakalama, oturum bağlamını koruma, proxy kullanımı ve veritabanı dışına uzanan riskleri denetleme gibi çalışma modellerini içerir. Bu bölümde amaç, bu özelliklerin nasıl veri ve ağ güvenliği açısından ele alınacağını kavramsal biçimde açıklamaktır.

> **Güvenlik sınırı:** Bu bölümde çalıştırılabilir tarama komutları, kimlik doğrulama veya oturum token örnekleri, hedefe ait HTTP isteği, proxy/Tor üzerinden tarama adımları veya sömürü yönergeleri bulunmaz. Tüm testler yazılı onaylı, yetkilendirilmiş ve izole laboratuvarlarda yapılmalıdır.

### HTTP İstek Dosyaları

Burp Suite, OWASP ZAP veya benzeri araçlarla yakalanan bir HTTP isteği dosyası, gönderilen URL, gövde, başlıklar, çerezler ve oturum bağlamını içerebilir. İstek dosyasını analiz etmek; hangi alanın test kapsamına alınacağını ve uygulamanın beklediği veri biçimini anlamayı sağlar.

Güvenli test hijyeni açısından:

- Gerçek kimlik bilgileri yerine sentetik laboratuvar hesapları kullanılmalıdır.
- İstek dosyası, rapora eklenmeden önce token, çerez, kişisel veri ve gizli başlıklar için reddakte edilmelidir.
- Dosya yalnızca yetkili test süresi boyunca saklanmalı ve sonra güvenli silme politikasıyla kaldırılmalıdır.
- Üretim sistemi isteği laboratuvarda doğrudan yeniden oynatılmamalıdır.

### POST Verisi ve İstek Gözlemlenebilirliği

POST verisi, form alanlarını, JSON alanlarını veya API gövdesini içerebilir. Bu gövdelerin güvenli biçimde incelenmesi; uygulamanın kullanıcı girdisini nasıl aldığını, hangi alanların veritabanı sorgusuyla ilişkili olabileceğini ve yanıt farklarını nasıl ürettiğini anlamaya yardımcı olabilir.

Savunma odaklı yaklaşım:

- Ham veri yerine sentetik alanlar ve örnek değerler kullanılmalıdır.
- İstek ve yanıt bütünlüğünü doğrulamak için yeterli log tutulmalı, ancak hassas gövde içeriği gereksiz saklanmamalıdır.
- Birebir üretim verisi laboratuvara taşınmamalıdır.
- Uygulama yanıtları, hata sayfaları, yönlendirmeler ve yanıt süreleri yalnızca izin verilen test bağlamında karşılaştırılmalıdır.

### Oturum ve Cache Dosyaları

Oturum veya cache dosyaları, önceki testlerin isteğini, belirlenen parametreleri, başlıkları ve bulgu durumunu saklayabilir. Bu dosyalar işlemleri tekrarlamayı ve sonuçları izlemeyi kolaylaştırsa da kimlik doğrulama bilgisi ve uygulama içeriği taşıyabilir.

Riskleri:

- Oturum dosyaları hassas çerez, token veya kişisel verileri içerebilir.
- Çalışma diziniyle birlikte artakalan dosyalar yetkisiz kullanıcıya açık hâle gelebilir.
- Eski veya yanlış oturumun yeniden kullanılması hedef dışında test veya hesap izni ihlaline yol açabilir.
- Cache içeriği hedef, zaman ve yanıt ayrıntılarıyla birlikte gizli bilgi toplayabilir.

Güvenlik önlemleri:

- Oturum dosyasına yalnızca test ekibinin ihtiyaç duyduğu kullanıcılar erişmelidir.
- Saklama süresi kısa tutulmalı ve görev sonunda güvenli biçimde silinmelidir.
- Dosyalarda çerezler, authorization başlıkları ve gizli alanlar yeniden paylaşılmadan önce reddakte edilmelidir.
- Laboratuvar dışında taşınan dosyalar şifrelenmeli ve açık depo, e-posta veya ticket ekine yüklenmemelidir.

### Başlıklar ve Çerezler

Başlıklar ve çerezler kimlik doğrulama, dil, cihaz bağlamı, isteğin yönlendirilmesi veya uygulama davranışını değiştiren ek bilgiler taşıyabilir. Bunların testte kullanılması, oturum bağlamının korunmasını sağlar; ancak gerçek oturumlar kullanıldığında veri sızıntısı ve hesap etkisi riski ortaya çıkarır.

Güvenli yaklaşım:

- Test ortamına ait sentetik oturumlar kullanılmalıdır.
- Gerçek kullanıcı oturumları yalnızca yazılı onay ve açık test kapsamı varsa ele alınmalıdır.
- Başlık ve çerez değerleri rapor, ekran görüntüsü veya notlara açık biçimde eklenmemelidir.
- Uygulama oturumlarının kısa ömürlü, ayrılmış ve test sonrası iptal edilebilir olması tercih edilmelidir.

### Proxy ve Tor

Proxy kullanımının amacı isteği gözlemlenebilir bir ağ aracından geçirmek veya test ile uygulama arasında denetimli yönlendirme sağlamaktır. Tor ise ağ trafiğini daha farklı bir ağ katmanı üzerinden yönlendirebilir. Bu özellikler loglama, gizlilik, uyumluluk ve hedef üzerinde iz bırakma açılarıyla dikkatle ele alınmalıdır.

Savunma ve test hijyeni:

- Proxy veya Tor kullanımı üretim hedeflerinde varsayılan olarak önerilmez.
- Yalnızca kurumsal izin, izole lab ve kayıtlı test kapsamı varsa kullanılmalıdır.
- Üçüncü taraf proxy veya anonim ağ hizmetleri hassas kimlik, istek ve oturum verisi taşıyabilir.
- Çıkış adresleri, proxy logları ve DNS etkinliği denetlenmeli, gereksiz veri saklanmamalıdır.
- Savunmada proxy ve Tor çıkışlarına ait beklenmeyen trafik, egress kuralları ve güvenlik loglarıyla izlenmelidir.

### Gelişmiş Veritabanı İşlevlerinin Riskleri

SQLMap'e ait gelişmiş özellikler; SQL sorgusu çalıştırma, işletim sistemi kabuğu veya komut işlevleri, dosya okuma/yazma ve bazı şartlarda ayrıcalık yükseltme gibi yeteneklere ulaşabilir. Bu özellikler veritabanı sınırını aşabilir ve uygulama sunucusu, dosya sistemi veya ağ üzerinde daha yüksek bir etkiye dönüşebilir.

Yüksek seviyeli riskler:

- Veritabanında çalıştırılabilir sorgular veri bütünlüğünü, yedeklemeyi veya kullanılabilirliği etkileyebilir.
- İşletim sistemi kabuğu, uygulama sunucusu hesaplarının kimlik doğrulama ve dosya sınırlarını aşabilir.
- Dosya okuma işlemleri gizli anahtar, çevre değişkeni veya konfigürasyon verisini açığa çıkarabilir.
- Dosya yazma işlemleri uygulama dosyalarını, yetkilendirme mantığını veya otomatik çalışan görevleri değiştirebilir.
- Ayrıcalık yükseltme, veritabanı yetkisinden işletim sistemi veya servis hesabı yetkisine geçiş riski yaratabilir.

Bu bölümü adım veya komut seviyesine indirmeden, savunma kontrollerine odaklanmak gerekir.

### Savunma Kontrolleri

- **Least privilege:** Uygulama veritabanı hesabına yalnızca gerekli tablolar, şemalar ve işlem türleri verilmelidir.
- **Veritabanı izolasyonu:** Veritabanı sunucusu gereksiz dışa çıkıştan ve uygulama dışı ağlardan izole edilmelidir.
- **Uygulama izolasyonu:** Web uygulaması, veritabanı ve sunucu servisleri farklı hesap ve yetki sınırlarında çalıştırılmalıdır.
- **Dosya sistemi kısıtı:** Veritabanı ve uygulama süreçlerinin hassas dosya yollarına yazma veya okuma yetkisi kaldırılmalıdır.
- **Ağ egress kontrolü:** Veritabanı sunucularının beklenmeyen DNS, HTTP veya dışa çıkış bağlantıları engellenmelidir.
- **İzleme:** Olağandışı sorgu yoğunluğu, dosya erişimi, işlem çalıştırma, süreç oluşumu ve uzun süren istekler loglanmalıdır.
- **Kimlik doğrulama:** Ayrılmış lab hesapları, kısa ömürlü oturumlar ve test sonrası oturum iptali kullanılmalıdır.
- **Retention ve redaksiyon:** Oturum dosyaları, proxy kayıtları ve HTTP istekleri en kısa sürede silinmeli, raporlanmadan önce hassas alanlar maskelemelidir.

### Kısa öğrenme notu

- Gelişmiş özelliklerin amacı isteği ve uygulama bağlamını incelemektir; bu bağlamın taşındığı dosya ve ağ verileri hassastır.
- Oturum dosyaları yalnızca test ekiplerinin ihtiyaç duyduğu süreyle ve sınırlı erişimle saklanmalıdır.
- Proxy ve Tor seçenekleri savunma açısından ağ görünürlüğü ve dışarı çıkış riskini arttırabilir.
- SQL, işletim sistemi ve dosya yetenekleri teknik olarak ayrılmalı; veritabanı hesabına uygulama veya sistem kabuğu yetkisi verilmemelidir.

## 13. Enjeksiyon Noktaları ve Filtre Atlatmaya Savunma Odaklı Bakış

SQL enjeksiyonunun etkilenebileceği alanlar yalnızca URL sorgu dizgesiyle sınırlı değildir. Parametreler, çerezler, başlıklar, yol değerleri, JSON gövdeleri ve form alanları, uygulamanın girdiyi veritabanı sorgusunda kullanmasına bağlı olarak risk yüzeyi oluşturabilir. Bu bölüm, bu yüzeylerin nasıl envantere alınacağını ve savunma açısından nasıl ele alınacağını anlatır.

> **Güvenlik sınırı:** Bu bölüm çalıştırılabilir SQLMap komutları, parametre işaretleyicileri, form veya site keşfi otomasyonu, payload örnekleri, filtre/WAF atlatma yöntemleri, tamper betiği adları veya kullanım talimatları sunmaz. Test kapsamı yalnızca yazılı onaylı staging/laboratuvar ortamlarıyla sınırlanmalıdır.

### Parametre ve Sorgu Dizgesi

URL sorgu dizgesindeki alanlar, uygulamanın arama, kimlik veya sayfalama gibi işlemlerinde veritabanına gönderilebilir. Risk oluşup oluşmadığı; girdi değerinin sorguda sabitlenmiş veri olarak mı yoksa sorgu sözdiziminin parçası olarak mı kullanıldığına bağlıdır.

Değerlendirme odağı:

- Alanın beklenen veri türünü ve sınırlarını belirlemek,
- Kullanıcı girdisinin geçersiz, eksik veya beklenmeyen değerlerle nasıl davrandığını gözlemlemek,
- Uygulama yanıtındaki hata, yönlendirme veya zaman farkının tekrarlanabilir olup olmadığını incelemek,
- Gerçek kullanıcı verisi yerine sentetik test değeri kullanmak.

### Çerezler

Çerezler oturum kimliği, tercih, bölge veya uygulama bağlamı gibi bilgileri taşıyabilir. Uygulama bu çerez değerini SQL sorgusunda kullandığında çerez değeri de enjeksiyon risk yüzeyi hâline gelebilir.

Savunma yaklaşımı:

- Oturum çerezleri kısa ömürlü ve test hesabına özel tutulmalıdır.
- Çerez değerleri rapor, ekran görüntüsü veya ticket eklerinde reddakte edilmelidir.
- Oturum bağlamı veritabanı sorgusunun dışında güvenli kimlik doğrulama katmanında doğrulanmalıdır.
- Güvenlik loglarında beklenmeyen oturum davranışı ve sorgu hataları izlenmelidir.

### Başlıklar

Başlıklar kimlik doğrulama, kullanıcı ajanı, istenen dil veya yönlendirme gibi işlevlerde kullanılabilir. SQL sorgusuna dolaylı olarak geçen bir özel başlık, uygulama boyutunda risk oluşturabilir.

Kontrol edilmesi gerekenler:

- Hangi başlıkların sunucu ve uygulama tarafından veritabanına aktarıldığını envantere almak,
- Gerçek token veya authorization değerlerini sentetik test bağlamıyla değiştirmek,
- Başlık kaynaklı hata ve yönlendirme davranışını loglar üzerinden doğrulamak,
- Beklenmeyen başlıkların uygulamaya ulaşmasını proxy, gateway veya doğrulama katmanlarında engellemek.

### Yol ve Rota Değerleri

URL yolunda bulunan müşteri kimliği, ürün adı veya kaynak kodu gibi değerler veritabanı sorgularında kullanılabilir. Bu nedenle rota parametreleri de sorgu girdisi olarak değerlendirilmelidir.

Savunma önerileri:

- Yol değerleri için katı veri türü ve izinli değer doğrulaması yapılmalıdır.
- Dahili tablo veya kayıt kimlikleri tahmin edilebilir numaralar yerine yetki kontrollerine bağlanmalıdır.
- Kimlik kontrolü, yalnızca görünür kimliği değil oturum sahibinin yetkisini doğrulamalıdır.
- Beklenmeyen rota değerleri genel hata yanıtlarıyla sonuçlandırılmalı ve ayrıntı loglara yönlendirilmelidir.

### JSON, Form ve API Alanları

JSON gövdeleri, form alanları veya API nesneleri iç içe alanlar ve çoklu veri türleri taşıyabilir. Uygulamanın bu alanları SQL sorgusuna doğrudan eklemesi, veri türüne ve bağlama göre risk oluşturabilir.

Savunma açısından:

- JSON şeması, beklenen alanlar ve veri türleri doğrulanmalıdır.
- Form ve API girdileri ayrı ayrı sınırlandırılmalı, tahmin edilmeyen alanlar reddedilmelidir.
- Parametreli sorgular kullanılarak kullanıcı verisi sorgu mantığından ayrılmalıdır.
- API gateway ve uygulama katmanında kullanıcı girdisi için tutarlı bir doğrulama politikası uygulanmalıdır.

### Second-Order SQL Injection

Second-order SQL injection, kullanıcı girdisinin ilk anda hemen işlenen sorguya eklenmeyip güvenli biçimde saklanması, daha sonra başka bir işlem veya sorgu tarafından kullanılmasıyla ortaya çıkabilir.

Örneğin bir profil veya ayar alanı ilk aşamada yalnızca saklanabilir; daha sonra yönetim ekranı veya raporlama işlevi bu değeri veritabanında başka bir sorguya ekleyebilir. Bu nedenle ilk istek tek başına sorunlu görünmeyebilir.

Savunma:

- Tüm kullanıcı girdileri, sonraki sorgu bağlamında bile veri olarak ayrıştırılmalıdır.
- Özellikle profil, kayıt, dosya adı ve rapor filtreleri gibi saklanan alanlar başlatılan ikinci işlemde yeniden değerlendirilmelidir.
- Saklanan değerler uygulama ve veritabanı dışında güvenli biçimde kodlanmalı ve ham sorguya eklenmemelidir.
- Birden fazla işlem katmanında oluşan veri akışı ile log korelasyonu yapılmalıdır.

### Test Kapsamını Envantere Alma

Her testten önce uygulama yüzeyi, riskli girdi türleri ve yetkili hedefler envantere alınmalıdır.

Önerilen envanter:

- GET, POST, çerez, başlık, rota ve JSON alanlarını listelemek,
- Her alanın veritabanı sorgusunda hangi bağlamda kullanılabileceğini belgelemek,
- Uygulama ortamını staging veya izole laboratuvarla sınırlandırmak,
- Yetkili hesaplar, test zaman aralığı ve durdurma koşullarını önceden belirlemek,
- Üretim verisi, gerçek oturum ve kişisel bilgi kullanımını kapsam dışı tutmak.

### Filtre ve WAF Savunmasına Bakış

Web Application Firewall ve uygulama filtreleri zararlı görünen girdiyi, beklenmeyen desenleri veya yüksek oranlı istekleri engellemeye yardımcı olabilir. Ancak tek başına güvenlik sınırı değildir. Girdi uygulamaya ulaştığında hala güvenli biçimde ayrıştırılmalı ve parametreli sorgular kullanılmalıdır.

Savunma öncelikleri:

- Parametreli sorgular ve bağlayıcılar,
- Veri türü, uzunluk, biçim ve izinli değer doğrulaması,
- WAF kurallarının güvenlik testleri ve loglarla doğrulanması,
- Kullanıcıya ham SQL veya veritabanı ayrıntısı vermeme,
- Beklenmeyen isteklerin, hata artışlarının ve oran sapmalarının loglanması,
- Erişim oranı ve tekrar girişimlerini sınırlandıran zaman ve oransal kontroller,
- Uygulama, veritabanı ve laboratuvar ağlarının birbirinden izole edilmesi.

### Kısa öğrenme notu

- Enjeksiyon noktaları, girdinin veritabanına nasıl geçtiğine ve sorguya nasıl bağlandığına göre oluşur.
- Second-order SQL injection; saklanan girdinin daha sonra başka bir sorgu bağlamında tekrar kullanılmasını inceler.
- WAF ve filtreler yardımcıdır ancak parametreli sorguların yerine geçmez.
- Test kapsamı, veri gizliliği ve geri dönüş planı yetkili staging/lab çalışmasının temel parçalarıdır.
