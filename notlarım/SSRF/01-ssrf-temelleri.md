# 1. Server-Side Request Forgery (SSRF) Temelleri

> **Tek cümlede özet:** SSRF, uygulamanın bir isteği sunucu tarafından belirlenen veya kullanıcı girdisinden etkilenen bir hedefe göndermesi ve bu isteğin güven sınırlarını aşmasıyla oluşan sunucu tarafı istek sahteciliği riskidir.

> [!NOTE]
> **Bu nottan ne öğreneceksin?**
> - SSRF'nin temel istek akışını ve olası etkilerini,
> - Kör SSRF'yi ve yetkili OAST gözlemlerinin ne anlama geldiğini,
> - URL filtrelerinin neden tek başına yeterli olmadığını,
> - Daha az belirgin SSRF giriş noktalarını ve temel savunma katmanlarını.

**Kaynaklar:** OWASP — [Server Side Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html), PortSwigger — [Server-side request forgery (SSRF)](https://portswigger.net/web-security/ssrf)

---

## 1. SSRF Nedir?

**Server-Side Request Forgery (SSRF)**, bir uygulamanın sunucu tarafında başka bir kaynağa istek göndermesi sırasında hedefin saldırgan tarafından seçilebilmesi veya etkilenebilmesiyle ortaya çıkan bir güvenlik zafiyetidir. Uygulama, istemci adına aracı gibi davranır; ancak sunucunun ağ konumu, kimlik bilgileri ve erişim izinleri istemciden farklı olabilir.

Bir uygulamanın URL alan bir özelliği tek başına zafiyet kanıtı değildir. Risk; bu hedefin nasıl doğrulandığına, sunucunun hangi kaynaklara erişebildiğine ve yanıtın nasıl kullanıldığına bağlıdır.

### İstek akışı

1. Kullanıcı bir URL veya URL'yi etkileyen bir değer sağlar.
2. Uygulama bu değeri işler; örneğin bir görseli içe aktarır, uzaktaki bir kaynağı önizler veya bir webhook adresine bağlanır.
3. Sunucu hedefe ağ isteği gönderir.
4. Hedef yanıtı uygulamaya döner; uygulama bu yanıtı kullanıcıya gösterebilir, işleyebilir veya yalnızca arka planda kullanabilir.

Temel güven sınırı, kullanıcının verdiği verinin sunucunun ağ erişimini yönlendirebilmesidir.

---

## 2. Olası Etkiler

SSRF'nin etkisi uygulamanın ve sunucunun erişim izinlerine göre değişir. Olası sonuçlar şunlardır:

- Uygulamanın kendi üzerinde çalışan ve dışarıya açılmayan hizmetlere istek gönderilmesi,
- İç ağdaki API veya yönetim hizmetlerine, uygulama sunucusunun ağ konumu üzerinden erişilmesi,
- Bulut veya platform ortamlarında hassas yapılandırma ya da kimlik bilgisi sağlayabilen servislerin hedeflenmesi,
- Dış sistemlere uygulama adına istek gönderilmesi; bu durumun kaynak tüketimine veya başka sistemlerde yan etkilere yol açması,
- Hedef yanıtının uygulama aracılığıyla açığa çıkması veya yanıtın davranışsal bir sinyal olarak kullanılabilmesi.

SSRF her zaman yanıt içeriğinin saldırgana gösterilmesi anlamına gelmez. Bazen yalnızca sunucunun hedefle bağlantı kurması bile etkili olabilir.

### Uygulamanın kendisine veya başka arka uç hizmetlerine giden istekler

Sunucunun kendisine yöneltilen istekler, uygulamanın normalde yalnızca yerel ağdan erişilebilen bileşenlerle konuşmasını sağlayabilir. Başka arka uç hizmetlerine giden istekler de ağ bölümlendirmesi veya erişim kontrolleri yanlış yapılandırılmışsa bu sınırları aşabilir.

Bu kavramsal örneklerde önemli olan belirli bir adres değil; uygulama sunucusunun, isteği başlatan kullanıcıdan daha geniş ağ erişimine sahip olabilmesidir. Bir hizmetin erişilebilir olması, o hizmete yapılan isteğin güvenli veya yetkili olduğu anlamına gelmez.

---

## 3. Neden Metin Tabanlı Hedef Filtreleri Yetmez?

Bir URL'yi yasaklı sözcükleri arayarak denetlemek güvenilir bir güvenlik sınırı oluşturmaz. URL'ler farklı biçimlerde gösterilebilir; uygulama, ağ kütüphanesi ve DNS çözümleyicisi aynı girdiyi farklı aşamalarda yorumlayabilir. Bu nedenle basit metin denetimi, isteğin gerçekten hangi adrese ulaşacağını tek başına belirleyemez.

Yönlendirmeler de benzer bir risk oluşturur: ilk hedef izinli görünse bile sunucu daha sonra başka bir adrese yönlendirilebilir. İlk URL'yi denetleyip takip edilen sonraki hedefleri denetlememek, ilk kontrolün amacını boşa çıkarabilir. Bu, belirli bir filtreyi atlatma tarifi değil, hedefin her bağlantı aşamasında güvenli biçimde doğrulanması gerektiğini gösteren bir tasarım ilkesidir.

Güvenli yaklaşım, URL metnini kontrol etmekle yetinmez; ayrıştırılan hedefi, DNS sonuçlarını, yönlendirme davranışını ve ağ katmanındaki erişimi birlikte ele alır.

---

## 4. Kör SSRF (*Blind SSRF*)

**Kör SSRF**, sunucunun dış hedefe istek göndermesine rağmen hedef yanıtının doğrudan kullanıcıya gösterilmediği durumdur. Yanıtı görememek, isteğin gerçekleşmediğini kanıtlamaz. Uygulama sonucu arka planda kullanabilir veya yalnızca dış sistemde gözlemlenebilir bir etkileşim oluşabilir.

Bu tür durumlarda güvenlik değerlendirmesi, tek bir yanıt içeriğine değil, yetkili test ortamında gözlemlenen kontrollü etkileşimlere dayanır.

### Yetkili OAST gözlemi

**OAST (Out-of-band Application Security Testing)**, test edilen uygulamanın dış bir gözlem noktasıyla kurduğu etkileşimleri izlemeye dayalı bir test yaklaşımıdır. Yalnızca test için yetkilendirilmiş uygulamalarda ve kontrol edilen bir OAST hizmetiyle kullanılmalıdır. Gözlem noktası, hedef sistemlere erişim denemek veya ağ taraması yapmak için kullanılmamalıdır.

- **Yalnızca DNS gözlemi:** Uygulama ya da onun kullandığı bir bileşen, gözlem alan adını çözümlemiş olabilir. Bu tek başına HTTP isteğinin tamamlandığını veya yanıt içeriğinin alındığını göstermez.
- **HTTP etkileşimi:** Gözlem noktasına HTTP isteği ulaşmış olduğuna dair daha güçlü bir işarettir. Yine de hangi uygulama bileşeninin isteği oluşturduğunu ve etkinin kapsamını bağlam içinde doğrulamak gerekir.
- **Etkileşim olmaması:** SSRF olmadığını kesin olarak kanıtlamaz. Ağ çıkışı kısıtları, kuyruklar, önbellek, zamanlama veya gözlem kapsamı sonucu etkileyebilir.

OAST bulgularını doğrularken yalnızca test isteğiyle ilişkilendirilebilen, zararsız etkileşimleri dikkate al; test kapsamı dışındaki sistemlere istek göndermeyi deneme.

---

## 5. Daha Az Belirgin Giriş Noktaları

SSRF riski yalnızca kullanıcıdan doğrudan tam bir URL alan özelliklerde aranmaz. Kullanıcı girdisi, uygulamanın sonradan birleştirdiği veya farklı bir bileşene aktardığı verileri de etkileyebilir:

- **URL'nin bir parçası:** Alan adı, yol, bağlantı noktası veya sorgu bileşeni gibi parçalar ayrı ayrı alınsa da sonradan bir URL oluşturmak için birleştirilebilir.
- **Harici kaynak ayrıştırma:** XML veya benzeri içerik biçimlerini güvenli olmayan şekilde işleyen ayrıştırıcılar, dış kaynakları sunucu tarafında yüklemeye çalışabilir.
- **URL taşıyan istek metaverisi:** `Referer` gibi başlıklar veya uygulamaya özgü başka metaveriler, başka bir servis tarafından URL olarak işlenebilir. Böyle bir başlığın bulunması kendi başına zafiyet değildir; uygulamanın onu nasıl kullandığı önemlidir.
- **Arka plan işleri ve entegrasyonlar:** Görsel/PDF önizleme, bağlantı önizleme, webhook, içe aktarma ve bildirim iş akışları istekleri kullanıcı yanıtı dışında başlatabilir.

İncelemede, dış kaynağa istek oluşturan her bileşeni ve bu bileşene ulaşan tüm kullanıcı kontrollü verileri takip etmek gerekir.

---

## 6. SSRF'e Karşı Savunma

SSRF savunması tek bir URL kontrolüne bırakılmamalıdır. Uygun kontroller, iş gereksinimine göre birden fazla katmanda uygulanmalıdır:

1. **Gerekli değilse sunucu tarafı URL getirme özelliğini kaldır.** Özellik gerekiyorsa kullanıcıların keyfî hedef seçmesine izin vermek yerine işlevin izinli hedeflerini daralt.
2. **İzin verilen hedefleri açıkça tanımla.** Mümkün olduğunda genel amaçlı URL yerine sabit servis adları veya sıkı bir izin listesi kullan.
3. **URL'yi standart bir ayrıştırıcıyla işle ve bileşenleri doğrula.** Beklenen şema, ana makine ve bağlantı noktası dışındaki biçimleri reddet; metin aramasıyla güvenlik kararı verme.
4. **DNS ve gerçek bağlantı hedefini denetle.** Özel, yerel, ayrılmış veya beklenmeyen adres aralıklarına yönelen bağlantıları politika gereği engelle. DNS sonucunu kontrol edip farklı bir sonuca bağlanılmasına izin verme.
5. **Yönlendirmeleri varsayılan olarak kapat veya her adımda yeniden doğrula.** Kontrol yalnızca ilk hedef üzerinde kalmamalıdır.
6. **Ağ çıkışını sınırla.** Uygulama sunucularının yalnızca ihtiyaç duydukları hedeflere ve bağlantı noktalarına erişmesine izin ver; iç ağ hizmetlerini genel uygulama katmanından ayır.
7. **İşlem kapsamını daralt.** Zaman aşımı, yanıt boyutu ve içerik türü sınırları koy; gereksiz kimlik bilgilerini giden isteklere ekleme.
8. **Yanıtı güvenli işle.** Alınan içeriği doğrulamadan HTML olarak sunma veya güvenilir veri kabul etme.
9. **Harici kaynak ayrıştırıcılarını güvenli yapılandır.** Kullanılmayan dış varlık ve kaynak yükleme özelliklerini devre dışı bırak.
10. **Günlükle ve izle.** Giden istekleri ve engelleme kararlarını kaydet; hassas başlıkları, sırları ve gereksiz kişisel verileri günlüklere yazma.

Bir kontrol başarısız olsa bile diğer katmanların riski sınırlaması hedeflenmelidir.

---

## 7. Mini Sözlük

| Terim | Açıklama |
| --- | --- |
| **SSRF** | Sunucunun kullanıcı girdisinin etkilediği hedefe istek göndermesinden doğan güvenlik riski. |
| **Kör SSRF** | İsteğin sunucudan çıkabildiği, ancak hedef yanıtının doğrudan kullanıcıya gösterilmediği SSRF durumu. |
| **OAST** | Yetkili testlerde dış etkileşimleri gözlemlemeye dayalı uygulama güvenliği testi yaklaşımı. |
| **DNS çözümlemesi** | Bir ana makine adının ağ adresine dönüştürülmesi. |
| **Egress kontrolü** | Sunucudan dışarıya giden ağ bağlantılarını hedef ve protokole göre sınırlayan politika. |
| **İzin listesi** | Uygulamanın erişmesine açıkça izin verilen hedeflerin tanımlı kümesi. |

---

## 8. Kendini Değerlendir

1. SSRF'de güven sınırı hangi noktada aşılır ve sunucunun ağ konumu neden önemlidir?
2. Bir uygulamanın yanıt içeriğini göstermemesi SSRF olasılığını neden ortadan kaldırmaz?
3. DNS gözlemi ile HTTP etkileşimi hangi farklı kanıtları sağlar?
4. İlk URL'yi denetlemek, yönlendirme izleyen bir istemciyi neden güvenli kılmayabilir?
5. Tam URL dışında hangi girdiler sunucu tarafı istek hedefini etkileyebilir?
6. Uygulama katmanı doğrulamasına ek olarak hangi ağ ve kaynak sınırları riski azaltır?
