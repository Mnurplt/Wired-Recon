# Basic SSRF against another back-end system

**Seviye:** Apprentice  
**Kapsam:** Yalnızca PortSwigger laboratuvarının sağladığı dahili ağ

## Amaç

Uygulamanın sunucu tarafındaki isteğinin, laboratuvar ağı içindeki başka bir arka uç servisine erişebildiğini gözlemlemek.

## Temel neden

Stok kontrolü servisi, kullanıcının etkileyebildiği bir hedefe sunucu tarafından istek gönderiyor. Uygulama sunucusunun dahili ağa erişebilmesi, bu özelliği başka iç servisleri bulmak veya onlara erişmek için riskli hâle getiriyor.

## İnceleme özeti

1. Laboratuvarda stok kontrolü isteğini yakala ve `stockApi` parametresini belirle.
2. İsteği Repeater’da inceleyerek, hedef URL’nin sunucu isteğini etkileyip etkilemediğini doğrula.
3. Yalnızca laboratuvarın açıkça verdiği hedef aralığı ve servis bilgileri içinde kal.
4. Yanıt farklılıklarını (durum kodu, yanıt uzunluğu ve içerik) kullanarak laboratuvarın beklediği servisi belirle.
5. Bulgu doğrulanınca laboratuvarın istediği işlemi eğitim ortamında tamamla.

## Öğrenilenler

- SSRF, uygulama sunucusunun erişebildiği dahili servisleri de etkileyebilir.
- Hata yanıtları ve yanıt biçimindeki farklılıklar, hedef servisin davranışına dair ipucu verebilir.
- Bu teknikler yalnızca açıkça yetkilendirilmiş laboratuvarlarda uygulanmalıdır; gerçek ağlarda izinsiz hedef keşfi yapılmamalıdır.

## Savunma notları

- Kullanıcı girdisiyle belirlenen hedeflere doğrudan istek göndermekten kaçın.
- Gerekliyse hedefleri dar bir izin listesiyle sınırla.
- Dahili servisleri uygulama katmanı kontrollerine ek olarak ağ katmanında da koru.
- İstek hedefini, DNS çözümlemesi ve yönlendirme sonrasında da doğrula.
