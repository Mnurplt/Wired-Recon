# SSRF with blacklist-based input filter

**Seviye:** Practitioner  
**Kapsam:** Yalnızca PortSwigger laboratuvarı

## Amaç

Zayıf bir kara listeyle korunan URL parametresinde, doğrulama ve URL’nin arka uçta yorumlanması arasındaki farkın SSRF’ye nasıl yol açabileceğini anlamak.

## Temel neden

Filtre, belirli anahtar sözcükleri ve adres biçimlerini engelliyor; ancak uygulamanın farklı bileşenleri girdiyi aynı şekilde normalleştirmiyor. Bu nedenle filtrelenmiş görünen bir değer, sonraki aşamada farklı yorumlanabiliyor.

## İnceleme özeti

1. Laboratuvar isteğinde hedef URL’yi taşıyan parametreyi belirle.
2. Filtrenin doğrudan hedef ve yol değerlerine nasıl tepki verdiğini gözlemle.
3. Laboratuvar kapsamında, filtreleme ile arka uçta yorumlama arasındaki normalleştirme farkını incele.
4. Erişim davranışını yalnızca sağlanan laboratuvar ortamında doğrula ve istenen görevi tamamla.

## Öğrenilenler

- Kara liste tabanlı doğrulama, adreslerin farklı gösterimlerini ve kodlama katmanlarını güvenilir biçimde kapsamayabilir.
- Bir bileşenin doğruladığı metin ile başka bir bileşenin kullandığı nihai hedef farklı olabilir.
- Güvenlik kontrolleri, verinin tüm dönüşüm ve çözümleme aşamalarını dikkate almalıdır.

## Savunma notları

- Kara liste yerine, izin verilen hedefleri ve protokolleri açıkça tanımlayan bir yaklaşım kullan.
- URL’yi tek ve tutarlı bir kanonik biçime dönüştürdükten sonra doğrula.
- Doğrulama ile isteği yapan bileşenin aynı hedef yorumunu kullandığından emin ol.
- Yerel, özel ve diğer hassas ağ hedeflerine erişimi engelle; bu kontrolü ağ katmanında da uygula.
