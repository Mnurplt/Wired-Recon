# LFI: Uygulama (Örnek Senaryo)

## Genel Bakış
Hedef uygulama, `404.php` değerini taşıyan bir `page` parametresi kullanıyor:
```
?page=404.php
```
URL'de görünen bu parametre, manipüle edilebilecek bir giriş noktası olarak dikkat çekiyor.

## Zafiyetin Tespiti
Parametre boş bırakıldığında uygulama hata veriyor: ilgili dizinde `index.php` dosyasının bulunamadığı belirtiliyor.

**Neden önemli?** Bu hata mesajı, `page` değerinin doğrudan bir dosya dahil etme işlevine (`include`/`require`) gittiğini ve uygulamanın dahili dizin yapısı hakkında bilgi sızdırdığını gösteriyor — zafiyetin varlığına dair ilk işaret.

## Zafiyetin İstismar Edilmesi
Hedef: `/etc/passwd` dosyasını okumak.

**Payload:**
```
../../../../etc/passwd
```

Bu payload, uygulamanın çalışma dizininden yeterli sayıda üst dizine çıkıp kök dizine ulaşarak `/etc/passwd` dosyasına erişiyor (bkz. [[file-inclusion]] Giriş notundaki `../` mantığı).

## Ek notlar (kaynak metinde yok)
- Kaynak metinde kaç adet `../` kullanıldığı görsellerde gösterilmiş ama metinde sayı belirtilmemiş; gerçek uygulamada doğru sayıyı bulmak genelde deneme-yanılma (ya da `../../../../../../../../etc/passwd` gibi fazlasını eklemek, çünkü fazla `../` zararsızdır — kök dizinden öteye çıkılamaz) ile yapılır.
- Bu örnekte başarı, dosyanın içeriğinin sayfada görüntülenmesiyle doğrulanır; gerçek bir pentest sırasında bu çıktı ekran görüntüsüyle veya çıktısıyla rapora eklenir.
