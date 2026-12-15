# 04 — Veritabanı Tasarımı: Performans ve Veri İzolasyonu

## 1. Temel Gerçek
* Lokal ortamda 10 satır veriyle şimşek gibi çalışan bir uygulama, canlı ortamda 10 bin+ satırda kilitlenebilir.
* **Performans ve veri güvenliği yalnızca uygulama kodunda değil, veritabanı tasarımında başlar.**

---

## 2. İndeksleme (Indexing) ve Full Table Scan
* **Full Table Scan:** İndeks bulunmayan bir tabloda veritabanı aradığı kaydı bulmak için tüm tabloyu baştan sona tarar; veri büyüdükçe sorgular dramatik biçimde yavaşlar.
* **İndeksleme:** Sık sorgulanan/filtrelenen doğru sütunlara indeks eklendiğinde veritabanı, tıpkı bir kitabın **içindekiler sayfası** gibi doğrudan hedef satıra atlar.

---

## 3. N+1 Sorgu Tuzağı ve Eager Loading
* **N+1 Problemi (En Sinsi Performans Katili):**
  * 100 siparişi çekmek için `1` sorgu atıp, ardından döngü içinde her siparişin müşteri bilgisi için `100` ayrı sorgu atmak (`1 + 100 = 101` sorgu) veritabanını boğar.
* **Çözüm — Eager Loading:** İlişkili verileri (örn. siparişler + müşteriler) baştan tek veya iki sorguda (JOIN / `IN` sorgusu ile) birlikte çekmek.

---

## 4. Multi-Tenant İzolasyonu ve Row-Level Security (RLS)
* Aynı veritabanını birden fazla şirket/kiracı (*tenant*) paylaşıyorsa her ilgili tabloda mutlaka **`tenant_id`** sütunu bulunmalıdır.
* **Risk:** Uygulama kodundaki tek bir sorguda `WHERE tenant_id = ?` filtresini unutmak, bir müşterinin gizli faturasının başka bir müşteriye gösterilmesine (kritik veri sızıntısına) yol açar.
* **Çözüm — Row-Level Security (RLS):**
  * Veri izolasyonunu yalnızca uygulama koduna bırakma; **veritabanı motoru düzeyinde** RLS politikaları tanımla.
  * Geliştirici sorguda `WHERE` şartını unutsa bile veritabanı motoru otomatik olarak yalnızca ilgili kiracının satırlarını döndürür.

---

## Kısa Özet
1. Doğru sütunları **indexle** (*full table scan*'den kaçın).
2. **N+1 sorgu tuzağına** düşme; **eager loading** kullan.
3. Multi-tenant sistemlerde veriyi **`tenant_id` + Row-Level Security (RLS)** ile veritabanı seviyesinde izole et.
