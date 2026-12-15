# 03 — Doğru REST API Tasarımı

## 1. Temel İlke
* Bir istek başarısız olduğunda `200 OK` dönüp gövdenin içine `"hata var"` yazmak yaygın bir tasarım hatasıdır.
* Doğru tasarlanmış bir REST API, **yanıt gövdesini (body) okumadan önce** yalnızca HTTP durum koduyla sonucu net biçimde anlatır.

---

## 2. Kaynak Odaklı URL Tasarımı
* REST mimarisinde URL **fiil değil, kaynak (isim)** olmalıdır.
* Aksiyonu URL içinde değil, **HTTP metodunda** ifade et:

| Kötü (Fiil Odaklı) | İyi (Kaynak + HTTP Metodu) |
| :--- | :--- |
| `/getUsers` | `GET /users` |
| `/createOrder` | `POST /orders` |

---

## 3. HTTP Durum Kodlarının Doğru Kullanımı
| Kod | Anlamı | Ne Zaman Kullanılır? |
| :--- | :--- | :--- |
| **200** | `OK` | Başarılı işlem |
| **201** | `Created` | Yeni bir kayıt başarıyla oluşturuldu |
| **400** | `Bad Request` | İstek sözdizimi/yapısı hatalı |
| **401** | `Unauthorized` | Kimlik doğrulaması (**authentication**) eksik |
| **403** | `Forbidden` | Kimlik biliniyor ama yetki (**authorization**) yok |
| **422** | `Unprocessable Entity` | Veri yapısal olarak doğru ama **iş kuralına** takıldı |
| **500** | `Internal Server Error` | Sunucu tarafında beklenmeyen hata |

> **İki Kritik Kural:**
> 1. **`401` ile `403`'ü asla karıştırma** (kimlik doğrulama eksikliği vs. yetki eksikliği).
> 2. **`500` hatalarını asla teknik detaylarıyla kullanıcıya sızdırma.**

---

## 4. Standart JSON Yanıt Zarfı (Response Envelope)
* Tüm uç noktalarda (endpoint) tek ve tutarlı bir JSON yapısı kullan: `success`, `data`, `message`, `errors`.
* **Faydası:** Frontend ve mobil ekipler her endpoint için ayrı hata ayrıştırma (*parsing*) kodu yazmak zorunda kalmaz.

```json
{
  "success": true,
  "data": { "id": 101 },
  "message": "Sipariş oluşturuldu",
  "errors": null
}
```

---

## Kısa Özet
1. **Kaynak odaklı URL** yaz, aksiyonu HTTP metoduna bırak.
2. **HTTP durum kodlarını** anlamına uygun kullan (`200/201/400/401/403/422/500`).
3. Tüm endpoint'lerde **standart JSON yanıt formatı** kurgula.
