# 02 — Temiz Kod (Clean Code) Temelleri

## 1. Neden Temiz Kod?
* Yazdığımız kod, yazıldığı süreden **10 kat daha fazla okunur**.
* Kısaltılmış belirsiz değişken isimleri ve iç içe geçmiş karmaşık bloklar projeyi yavaşlatır.
* **Temel Amaç:** Kodun yalnızca makine tarafından değil, **insan tarafından da zahmetsizce okunabilmesini** sağlamaktır.

---

## 2. Temel Kurallar

### 1. Kural: Niyetini Açık Eden İsimler Seç
* `tmp`, `data` gibi belirsiz kısaltmalar yerine anlamlı isimler kullan: `activeUserCount`, `calculateInvoiceTotal`.
* Mantıksal (*boolean*) değişkenlerde net önekler tercih et: `isActive`, `hasPermission`, `canEdit`.

### 2. Kural: Tutarlılık (Consistency)
* Aynı kavram için tek bir fiil seç: Bir yerde `getUser`, başka yerde `fetchUser` veya `loadUser` kullanma.
* Dosya ve değişkenlerde projenin benimsediği adlandırma standardına (`camelCase`, `PascalCase`, `snake_case`) sadık kal.

### 3. Kural: Küçük ve Tek İş Yapan Fonksiyonlar
* 100 satırlık dev bir fonksiyon hem test edilemez hem de hataya açıktır.
* **Doğrulama**, **hesaplama** ve **veri kaydı** gibi sorumlulukları iyi isimlendirilmiş yardımcı fonksiyonlara böl.

---

## 3. Early Return (Erken Dönüş) Deseni
* İç içe 4 katmanlı `if-else` blokları kodu okumayı ve bakımını neredeyse imkânsız hale getirir.
* **Çözüm:** Önce hata ve sınır durumlarını kontrol edip hemen `return` et. Böylece ana iş mantığı en sığ ve temiz girinti seviyesinde kalır.

```python
# Kötü: İç içe derin bloklar
if user:
    if user.is_active:
        if user.has_permission:
            process(user)

# İyi: Early Return ile düzleştirilmiş akış
if not user or not user.is_active or not user.has_permission:
    return
process(user)
```

---

## 4. Sihirli Sayılar (Magic Numbers) ve Yorumlar
* **Sihirli Sayılardan Kaçın:** Kodun ortasına `86400` gibi açıklamasız sayılar bırakma; bunu anlamlı bir sabite dönüştür (`SECONDS_IN_A_DAY = 86400`).
* **"Ne" Değil, "Neden" Yorumu Yaz:** Yorum satırlarında kodun *ne yaptığını* değil, *neden o kararın verildiğini* açıkla. İyi isimlendirilmiş kod zaten kendi kendini anlatır.

---

## Kısa Özet
* **Niyetini anlatan tutarlı isimler** seç.
* **Küçük, tek iş yapan fonksiyonlar** yaz.
* **Early return** ile iç içe blokları düzleştir.
* Sihirli sayıları sabitlere taşı ve yorumlarda **kararın nedenini** açıkla.
