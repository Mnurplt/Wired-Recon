# Önleme ve Korunma Yöntemleri

Server-Side Template Injection (SSTI) zafiyetlerini önlemek, temel olarak tek bir ana prensibe dayanır: **Kullanıcı tarafından sağlanan içeriğin asla şablon kodu olarak işlenmesine izin verme.** Bu bölümde, SSTI'ye karşı savunmak için kullanılabilecek en etkili stratejileri ve en iyi uygulamaları inceleyeceğiz.

## 1. Veriyi Şablondan Her Zaman Ayrı Tut (Primary Defense)

Bu, SSTI'yi önlemenin en temel ve en önemli kuralıdır. Kullanıcıdan gelen veriler, asla doğrudan şablon dizesiyle birleştirilmemelidir. Bunun yerine, veriler her zaman şablon motorunun `render` fonksiyonuna ayrı bir "context" (bağlam) nesnesi olarak geçirilmelidir.

**Güvensiz Yöntem (Python/Flask):**

```python
# GÜVENSİZ: Kullanıcı girdisi şablonun bir parçası
name = request.args.get('name')
template = f"<h1>Hello, {name}</h1>"
return render_template_string(template)
```

**Güvenli Yöntem (Python/Flask):**

```python
# GÜVENLİ: Veri, şablona ayrı bir değişken olarak geçiriliyor
name = request.args.get('name')
return render_template('profile.html', name=name)
```

Bu yöntem, şablon motorunun kullanıcı girdisini çalıştırılabilir kod olarak değil, yalnızca bir metin dizesi olarak ele almasını sağlar. Motor, `name` değişkenine varsayılan olarak HTML kaçış (escaping) işlemi uygulayarak XSS gibi diğer zafiyetlere karşı da koruma sağlar.

## 2. Sandbox (Korumalı Alan) Kullanımı

Birçok modern şablon motoru, potansiyel olarak tehlikeli fonksiyonlara ve nesnelere erişimi kısıtlayan bir sandbox özelliği sunar. Sandbox'ı etkinleştirmek ve doğru yapılandırmak, bir SSTI zafiyeti oluşsa bile etkisini önemli ölçüde sınırlayabilir.

**Sandbox'ın Amacı:**

- `os.system`, `eval`, `__import__` gibi tehlikeli fonksiyonlara erişimi engellemek.
- Sadece güvenli olarak işaretlenmiş metotların ve niteliklerin çağrılmasına izin vermek.
- Şablonun kaynak tüketimini sınırlamak (örneğin, sonsuz döngüleri önlemek).

**Örnek - Twig'de Sandbox Etkinleştirme (PHP):**

```php
use Twig\Sandbox\SecurityPolicy;
use Twig\Extension\SandboxExtension;

// Sadece 'if' etiketine ve 'escape' filtresine izin ver
$tags = ['if'];
$filters = ['escape'];
$methods = []; // Hiçbir nesne metoduna izin verme

$policy = new SecurityPolicy($tags, $filters, $methods);
$sandbox = new SandboxExtension($policy, true); // 'true' sandbox'ı global olarak etkinleştirir
$twig->addExtension($sandbox);
```

> **Önemli Not:** Sandbox, güçlü bir savunma katmanıdır ancak yanılmaz değildir. Geçmişte çeşitli şablon motorlarının sandbox'larında atlatma (escape) zafiyetleri bulunmuştur. Bu nedenle, sandbox tek başına bir savunma mekanizması olarak görülmemeli, birincil savunma olan "veriyi şablondan ayırma" kuralıyla birlikte kullanılmalıdır.

## 3. "Logic-less" (Mantıksız) Şablon Motorları Tercih Etme

Eğer uygulamanızın gereksinimleri karmaşık sunucu tarafı mantığı gerektirmiyorsa, "logic-less" olarak adlandırılan şablon motorlarını kullanmayı düşünebilirsiniz. Mustache ve Handlebars gibi motorlar bu kategoriye girer.

Bu motorlar, tasarımları gereği sadece değişken yerleştirme gibi çok temel işlemler yapabilirler. Döngüler, koşullu ifadeler veya fonksiyon çağırma gibi karmaşık mantıksal yetenekleri yoktur. Bu kısıtlı yetenek seti, SSTI saldırı yüzeyini neredeyse tamamen ortadan kaldırır.

## 4. Girdi Doğrulama ve Temizleme

Bir savunma katmanı olarak, kullanıcıdan gelen girdiyi temizlemek (sanitization) veya doğrulamak (validation) da faydalı olabilir. Şablon sözdiziminde kullanılan özel karakterleri (`{`, `}`, `$`, `%`, `_` vb.) reddeden veya kaldıran bir filtre uygulanabilir.

Ancak bu yöntem, tek başına güvenilir değildir. Saldırganlar, bu tür filtreleri atlatmak için kodlama (encoding) teknikleri veya daha az bilinen şablon ifadeleri kullanabilirler. Bu nedenle, girdi temizleme yalnızca derinlemesine savunma (defense-in-depth) stratejisinin bir parçası olarak görülmeli ve asla birincil savunma yöntemi olarak kullanılmamalıdır.
