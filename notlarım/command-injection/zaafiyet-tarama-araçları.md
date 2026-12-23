# Command Injection Zafiyeti Tarama Araçları: Commix

> **Tek cümlede:** Commix, önceki notlarda elle yaptığımız şeyi (payload deneme, sonuç/gecikme kontrolü, filtre atlatma) **otomatikleştiren** bir araçtır.

## 1. Ne işe yarar?

| Özellik | Açıklaması |
|---|---|
| Tespit ve istismar | Command Injection açıklarını otomatik bulur ve sömürür |
| Enjeksiyon teknikleri | Klasik (result-based), kör (blind), zaman tabanlı |
| Gelişmiş özellikler | OOB (Out-of-Band) enjeksiyon, manipülasyon, payload kodlama |
| Uyumluluk | Unix-benzeri ve Windows; birçok sunucu/framework |

> Bu tablo önceki notlarda gördüğün **result-based** ve **blind** kavramlarının karşılığı. Commix ikisini de otomatik dener.

## 2. Kurulum

```bash
git clone https://github.com/commixproject/commix.git commix
cd commix
python commix.py
```

## 3. Temel kullanım

```bash
python commix.py <params>
```

| Parametre | Görevi |
|---|---|
| `--url="http://example.com/index.php"` | Hedef URL'yi belirtir |
| `--data="command=test"` | Test edilecek POST verisini/parametresini belirtir |
| `--method=POST` | İstek yöntemini belirtir |

**Örnek:**
```bash
python commix.py --url="http://example.com/index.php" --data="command=test" --method=POST
```

> **Belgede olmayan ek notlar:**
> - GET parametresi test edilecekse `--data` yerine doğrudan `--url="http://example.com/index.php?command=test"` kullanılır; Commix `test` değerini otomatik olarak payload'larla değiştirir.
> - Bu tür araçlar yalnızca **izinli test ortamlarında** (lab, CTF, yazılı yetki) kullanılmalıdır.

## 4. Kendini yokla
1. Commix'in "zaman tabanlı" enjeksiyon modu, önceki notlardan hangi tekniğe (result-based mi, blind mi) karşılık gelir? Neden?
2. `--data` yerine `--url` içinde parametre vermek ne zaman daha mantıklı olur?
3. Commix otomatik tarama yaparken filtre atlatma notundaki teknikleri (tırnak, `$IFS`, `$()` vb.) de dener. Bunu elle yapmak yerine araçla yapmanın bir dezavantajı olabilir mi?
