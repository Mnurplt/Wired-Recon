Giriş
Server-Side Template Injection (SSTI) Nedir?

Server-Side Template Injection (SSTI), bir saldırganın sunucu tarafında kullanılan bir şablon motoruna (template engine) zararlı kod enjekte etmesiyle ortaya çıkan bir web güvenlik zafiyetidir. Geliştiriciler, dinamik web sayfaları oluşturmak için genellikle şablon motorlarını kullanır. Bu motorlar, statik bir şablon dosyasını (HTML, e-posta vb.) ve dinamik verileri birleştirerek son kullanıcıya gösterilecek olan nihai içeriği üretir.

Eğer kullanıcıdan gelen veriler (URL parametreleri, form girdileri vb.) yeterince temizlenmeden (sanitize edilmeden) doğrudan şablon motoruna gönderilirse, saldırganlar bu durumu istismar edebilir. Şablon motorunun kendi sözdizimini (syntax) kullanarak, sunucu üzerinde beklenmedik komutlar çalıştırabilir, hassas dosyalara erişebilir ve hatta sunucunun tam kontrolünü ele geçirebilirler. Bu yönüyle, SSTI oldukça kritik ve tehlikeli bir zafiyet türüdür.

Template Engine Nedir?

Template Engine (Şablon Motoru), yazılım geliştirmede sıkça kullanılan bir araçtır. Temel amacı, veri ve şablonu birleştirerek dinamik içerik üretmektir. Şablon, genellikle HTML gibi statik bir yapıya sahiptir ve içinde dinamik verilerin nereye yerleştirileceğini belirten özel etiketler veya ifadeler (placeholders/variables) barındırır.

Bunu bir mektup şablonuna benzetebiliriz:

Merhaba {{kullanici_adi}},

Siparişiniz ({{siparis_no}}) başarıyla oluşturulmuştur.

Bu şablonda {{kullanici_adi}} ve {{siparis_no}} dinamik olarak doldurulacak alanlardır. Şablon motoru, bu şablonu ve gerçek verileri (örneğin, "Ahmet" ve "12345") alarak aşağıdaki gibi bir çıktı üretir:

Merhaba Ahmet,

Siparişiniz (12345) başarıyla oluşturulmuştur.

Popüler şablon motorlarına örnekler:

Dil	Şablon motorları
Python	Jinja2, Mako
PHP	Twig, Smarty
Java	Freemarker, Velocity

SSTI zafiyeti, bu motorların sadece basit değişken yerleştirme değil, aynı zamanda döngüler, koşullu ifadeler ve hatta fonksiyon çağırma gibi daha karmaşık mantıksal işlemleri de yapabilmesinden kaynaklanır.

SSTI Saldırılarının Etkileri

SSTI zafiyetinin etkileri, kullanılan şablon motoruna ve uygulamanın yapılandırmasına bağlı olarak değişiklik gösterse de genellikle oldukça ciddidir. Potansiyel etkiler şunlardır:

Uzaktan Kod Çalıştırma (Remote Code Execution - RCE): En tehlikeli sonuçtur. Saldırgan, sunucu üzerinde keyfi komutlar çalıştırarak sunucunun tam kontrolünü ele geçirebilir.
Hassas Bilgilerin Sızdırılması: Saldırgan, sunucudaki hassas dosyaları (/etc/passwd gibi), veritabanı bağlantı bilgilerini, API anahtarlarını veya uygulama kaynak kodlarını okuyabilir.
Sunucu Tarafı İstek Sahteciliği (Server-Side Request Forgery - SSRF): Saldırgan, zafiyetli sunucuyu bir vekil (proxy) olarak kullanarak ağ içindeki diğer sunuculara veya servislere istekler gönderebilir.
Hizmet Reddi (Denial of Service - DoS): Saldırgan, şablon motorunu sonsuz döngüye sokacak veya aşırı kaynak tüketecek kodlar enjekte ederek uygulamanın veya sunucunun hizmet veremez hale gelmesini sağlayabilir.
Temel Kavramlar
Kavram	Açıklama
Template (Şablon)	İçinde dinamik verilerin yerleştirileceği alanlar barındıran statik bir metin veya dosyadır. (Örn: bir HTML sayfası).
Template Expression (Şablon İfadesi)	Şablon içinde dinamik içeriği belirtmek için kullanılan özel sözdizimidir. Örnek olarak {{ user.name }} veya {% if user.isAdmin %} gibi ifadeler verilebilir.
Payload	Güvenlik zafiyetini sömürmek için kullanılan, şablon motorunun sözdizimine uygun olarak hazırlanmış zararlı kod parçasıdır.
Sandbox (Korumalı Alan)	Şablon motorlarının, tehlikeli olabilecek fonksiyonlara veya nesnelere erişimi kısıtlamak için oluşturduğu güvenlik ortamıdır. SSTI sömürüsü genellikle bu korumalı alanı atlatmaya odaklanır.
