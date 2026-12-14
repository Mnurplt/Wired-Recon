# Basic SSRF against the local server

**Seviye:** Apprentice  
**Kapsam:** Yalnızca PortSwigger laboratuvarı

## Amaç

Stok kontrolü için kullanılan `stockApi` parametresinin, sunucuya bir URL isteği yaptırabildiğini ve bunun yerel yönetim arayüzüne erişmek için kötüye kullanılabildiğini anlamak.

## Temel neden

Uygulama, kullanıcıdan gelen URL’yi yeterince doğrulamadan sunucu tarafında getiriyor. İstek sunucudan çıktığı için, dışarıdan erişilemeyen yerel bir yönetim arayüzüne ulaşabiliyor.

## İnceleme özeti

1. Laboratuvarda bir ürünün stok kontrolü isteğini Burp Proxy ile gözlemle.
2. İsteği Repeater’a gönder ve `stockApi` parametresinin rolünü incele.
3. Laboratuvarın izin verdiği kapsamda, sunucu tarafındaki isteğin yerel arayüze erişip erişemediğini doğrula.
4. Yönetim arayüzüne erişim doğrulanırsa, laboratuvarın istediği işlemi yalnızca sağlanan eğitim ortamında tamamla.

## Öğrenilenler

- SSRF, uygulamanın sunucu tarafında yaptığı istekleri etkileyebilme zafiyetidir.
- Yerel servislere erişim, aynı servislere dış ağdan erişim mümkün olmasa bile risk oluşturabilir.
- Kullanıcı girdisinden alınan URL’ye güvenmek yeterli bir doğrulama değildir.

## Savunma notları

- Hedef adresleri güvenilir bir izin listesiyle sınırla.
- URL’yi doğrularken yalnızca metinsel biçime değil, çözümlenen hedef adrese de bak.
- Yerel ve özel ağ hedeflerine giden istekleri engelle.
- Sunucunun ağ erişimini gerekli servislerle sınırlandır.
