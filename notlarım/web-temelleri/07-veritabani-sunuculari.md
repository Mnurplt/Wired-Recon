# 07 — Veri Tabanı Sunucuları (SQL & NoSQL)

> [!NOTE]
> **Modül Hedefi:** Uygulamaların kalıcı veri katmanı olan **SQL (RDBMS)** ve **NoSQL** veri tabanı sunucularının çalışma mantığını, varsayılan portlarını, sorgu yapılarını ve veri katmanı güvenlik risklerini kavramak.

---

## 1. Veri Tabanı Sunucusu ve DBMS Mimarisi

**Veri tabanı sunucusu**, bir **DBMS (*Database Management System*)** çalıştırarak uygulamalara yapılandırılmış veri depolama, hızlı sorgulama, yetkilendirme ve yedekleme/kurtarma hizmetleri sunar. 1960'ların düz dosya (*flat-file*) sistemlerinden bugün hem ilişkisel (**RDBMS**) hem de dağıtık **NoSQL** sistemlerine evrilmiştir.

```mermaid
flowchart LR
    DB["Veri Tabanları"] --> SQL["SQL (Tablo)<br/>MySQL · PostgreSQL · Oracle · MSSQL"]
    DB --> NOSQL["NoSQL (Esnek)<br/>MongoDB · Redis · Cassandra · Neo4j"]

    style DB fill:#1e3a8a,stroke:#60a5fa,color:#ffffff
    style SQL fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style NOSQL fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

---

## 2. SQL (*Structured Query Language*) Veri Tabanları

Verileri **sıkı şemalı** satır ve sütunlardan oluşan tablolarda saklar; tablolar arası ilişkiler birincil/yabancı anahtarlarla (*Primary / Foreign Key*) korunur.

### ACID Prensipleri (İşlem Güvenilirliği)
Bir banka havalesi (A hesabından 100 TL düş, B hesabına 100 TL ekle) üzerinden **ACID**:
* **A — Atomicity (Atomiklik):** Ya her iki adım da tamamlanır ya da hata olursa tümü geri alınır (*rollback*).
* **C — Consistency (Tutarlılık):** İşlem öncesi ve sonrası tüm şema ve bakiye kuralları geçerli kalır.
* **I — Isolation (İzolasyon):** Aynı anda çalışan diğer işlemler ara/tamamlanmamış durumu görmez.
* **D — Durability (Dayanıklılık):** Onaylanan (*commit*) işlem elektrik kesintisinde bile kalıcıdır.

### Popüler SQL Sunucuları ve Varsayılan Portlar

| DBMS | Port | Öne Çıkan Özellikler | Yaygın Kullanım |
| :--- | :---: | :--- | :--- |
| **MySQL / MariaDB** | `3306` | LAMP yığınının parçası; replication, sharding, yüksek erişilebilirlik. | Web siteleri, CMS (WordPress), forumlar, KOBİ uygulamaları. |
| **PostgreSQL** | `5432` | Nesne-ilişkisel; MVCC, JSONB, GIS desteği ve yüksek standart uyumluluğu. | Finans, büyük ölçekli CRM/ERP, modern web/API servisleri. |
| **Oracle DB** | `1521` | Kurumsal ölçekte yüksek güvenilirlik, güvenlik ve performans. | Bankacılık, ERP, e-ticaret, veri ambarları. |
| **Microsoft SQL Server** | `1433` | Güçlü BI/analiz araçları; `.NET` ve Active Directory ile sıkı entegrasyon. | `.NET` kurumsal uygulamaları, iş zekâsı. |

### Örnek SQL Sorguları
```sql
-- MySQL
SELECT * FROM users WHERE age > 18;

-- PostgreSQL
INSERT INTO books (name, author) VALUES ('Animal Farm', 'George Orwell');

-- Oracle
UPDATE employees SET salary = salary * 1.05 WHERE department_id = 10;

-- Microsoft SQL Server
UPDATE orders SET status = 'delivered' WHERE order_no = 100;
```

---

## 3. NoSQL Veri Tabanları

İlişkisel olmayan, **esnek şemalı (*schemaless*)** ve **yatay ölçeklenebilirliğe (*scale-out*)** odaklanan veri tabanlarıdır. Büyük veri hacimleri ve düşük gecikmeli dağıtık sistemler için tercih edilir.

| DBMS | Model | Port | Öne Çıkan Özellikler | Yaygın Kullanım |
| :--- | :--- | :---: | :--- | :--- |
| **MongoDB** | Belge (*Document*) | `27017` | JSON/BSON belgeler, hızlı şema evrimi. | Doküman depolama, kataloglar, gerçek zamanlı analitik. |
| **Cassandra** | Sütun (*Column*) | `9042` | Lineer yatay ölçeklenme, tek arıza noktası (*SPOF*) yok. | IoT / zaman serisi verileri, yüksek yazma yoğunluklu sistemler. |
| **Redis** | Anahtar–Değer | `6379` | RAM tabanlı milisaniye altı hız (opsiyonel disk kalıcılığı). | Oturum (*session*) yönetimi, önbellek (*cache*), rate limiting, kuyruklar. |
| **Neo4j** | Grafik (*Graph*) | `7687` | Düğüm (*node*) ve kenar (*relationship*) tabanlı sorgulama. | Sosyal ağlar, öneri motorları, sahtekârlık (*fraud*) analizi. |

### Örnek NoSQL Sorguları
```javascript
// MongoDB
db.users.find({ name: "John" });
```
```sql
-- Cassandra (CQL)
SELECT * FROM user_status WHERE status = 'active';
```
```redis
# Redis
SET session_536fb1022357d8c410 '{ "id":"d32d5b69-03a3-4783-a519-b55bdaea5e88", "name": "John", "role": "admin" }'
```

---

## 4. SQL vs. NoSQL Hızlı Karşılaştırma

| Kriter | SQL (RDBMS) | NoSQL |
| :--- | :--- | :--- |
| **Veri Modeli** | Sıkı şemalı tablolar ve ilişkiler | Esnek belge / anahtar-değer / sütun / grafik |
| **Ölçekleme** | Ağırlıklı dikey (*scale-up*) | Doğal yatay (*scale-out*) |
| **Tutarlılık** | Sıkı **ACID** uyumluluğu | Genellikle **BASE / Eventual Consistency** |
| **Birincil Enjeksiyon Riski** | **SQL Injection** (`' OR 1=1--`) | **NoSQL Injection** (`{"$ne": null}`) |

---

## 5. Pentest & Güvenlik Perspektifi

> [!CAUTION]
> **Veri Katmanı En Kritik Hedeflerdir:** Bir ağ keşfinde (`nmap`) `3306`, `5432`, `1433`, `27017` veya `6379` portlarının internete açık bulunması ciddi bir yapılandırma hatasıdır. Özellikle kimlik doğrulamasız bırakılmış **Redis (6379)** veya **MongoDB (27017)** örnekleri doğrudan veri sızıntısına ve hatta uzaktan kod çalıştırmaya (**RCE**) yol açabilir.

### Temel Savunma Kuralları
1. **Ağ İzolasyonu:** Veritabanı sunucuları yalnızca iç ağdan (`127.0.0.1` veya özel VPC/subnet) erişilebilir olmalı, dış internete kapatılmalıdır.
2. **Parametreli Sorgular (*Prepared Statements*):** Kullanıcı girdisi asla doğrudan SQL/NoSQL sorgusuna metin olarak eklenmemeli; parametre bağlama (*parameterized queries*) veya güvenli ORM kullanılmalıdır.
3. **En Az Ayrıcalık (*Least Privilege*):** Web uygulaması veritabanına `root` / `sa` / `postgres` süper kullanıcılarıyla değil, yalnızca gereken tablolara sınırlı yetkisi olan bir servis hesabıyla bağlanmalıdır.

### Pratik Servis Keşfi (Ağ Taraması Örneği)
```bash
# Yaygın veritabanı portlarını (MySQL, PostgreSQL, MSSQL, Oracle, MongoDB, Redis) tarama
nmap -sV -p 1433,1521,3306,5432,6379,9042,27017 <HEDEF_IP>
```
