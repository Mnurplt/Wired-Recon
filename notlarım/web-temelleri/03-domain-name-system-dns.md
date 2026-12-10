# 03 — Domain Name System (DNS)

> [!NOTE]
> **Modül Hedefi:** DNS'in hiyerarşik çözümleme mekanizmasını, temel kayıt türlerini ve DNS'in pasif/aktif keşif (*reconnaissance*) süreçlerinde nasıl kullanıldığını öğrenmek.

---

## 1. DNS Nedir ve Neden Doğdu?

**Domain Name System (DNS)**, insanlar tarafından okunabilen alan adlarını (`www.example.com`) ağ yönlendirmesinde kullanılan IP adreslerine (`93.184.216.34`) çeviren **dağıtık ve hiyerarşik** sistemdir (genellikle *internetin telefon rehberi* olarak anılır).

* **Tarihçe:** 1980'lerin başında ARPANET'te tüm eşleştirmeler merkezi **`hosts.txt`** dosyasında tutuluyordu. Ağ büyüdükçe tek dosyayı yönetmek imkânsızlaştı; **1983'te Paul Mockapetris ve Jon Postel** (`RFC 882` / `RFC 883`) dağıtık DNS mimarisini tanıttı.
* **Port:** Standart DNS sorguları **UDP 53** üzerinden çalışır; büyük yanıtlar (DNSSEC) ve **Zone Transfer (AXFR)** işlemleri için **TCP 53** kullanılır.

---

## 2. Alan Adı Hiyerarşisi

Alan adları sağdan sola doğru kökten yaprağa uzanan bir ağaç yapısı oluşturur:

```mermaid
flowchart LR
    A["www<br/>(Subdomain)"] --- B["example<br/>(Domain)"] --- C[".com<br/>(TLD)"]

    style A fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style B fill:#1e40af,stroke:#60a5fa,color:#ffffff
    style C fill:#b45309,stroke:#fbbf24,color:#ffffff
```

* **TLD (*Top-Level Domain*):** `.com`, `.org`, `.gov`, `.edu` (klasik), `.tr`, `.uk`, `.de` (**ccTLD** — ülke kodları), `.tech`, `.dev`, `.guru` (modern **gTLD**).
* **SLD (*Second-Level Domain*):** Kurumun veya projenin kaydettirdiği ana ad (`example`).
* **Subdomain (Alt Alan Adı):** Kurum içi farklı servisleri ayırmak için kullanılır (`www`, `api`, `staging`, `vpn`).

---

## 3. DNS Sunucu Rolleri ve Çözümleme Akışı

Bir istemci `www.example.com` adresini sorduğunda **Recursive Resolver** (ISP veya `1.1.1.1`/`8.8.8.8`), önbelleğinde kayıt yoksa sırasıyla kök, TLD ve yetkili sunucularla konuşur:

```mermaid
flowchart LR
    U["Tarayıcı"] -->|"1. IP sor"| R["DNS Resolver"]
    R -->|"2. TLD bul"| Root["Root Sunucu"]
    Root -->|"3. Yetkili bul"| TLD["TLD (.com)"]
    TLD -->|"4. IP al"| Auth["Yetkili Sunucu"]
    Auth -.->|"5. IP adresi döner"| U

    style U fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style R fill:#4338ca,stroke:#818cf8,color:#ffffff
    style Root fill:#b45309,stroke:#fbbf24,color:#ffffff
    style TLD fill:#6d28d9,stroke:#a78bfa,color:#ffffff
    style Auth fill:#0f766e,stroke:#2dd4bf,color:#ffffff
```

* **Yetkili Ad Sunucusu (*Authoritative Name Server*):** Alan adının resmi DNS kayıtlarını barındıran tek kesin kaynak.
* **Özyineli Çözücü (*Recursive Resolver*):** İstemci adına tüm çözümleme zincirini yürütür ve sonuçları **TTL (*Time to Live*)** süresi boyunca önbellekte saklar.
* **Kök Ad Sunucuları (*Root Name Servers*):** Hiyerarşinin en üstündeki 13 mantıksal sunucu kümesi (`a.root-servers.net` – `m.root-servers.net`); sorguları doğru TLD sunucusuna yönlendirir.

---

## 4. DNS Kayıt Türleri

| Kayıt | İşlev | Güvenlik / Recon Açısından Önemi |
| :--- | :--- | :--- |
| **`A`** | Alan adını **IPv4** adresine eşler. | Hedefin gerçek sunucu IP'sini (veya CDN/WAF arkasında olup olmadığını) gösterir. |
| **`AAAA`** | Alan adını **IPv6** adresine eşler. | Bazen WAF yalnızca IPv4'te aktifken IPv6 üzerinden doğrudan sunucuya ulaşılabilir. |
| **`CNAME`** | Bir alan adını başka bir alan adına yönlendirir. | Sahipliği düşmüş üçüncü parti servislere işaret ediyorsa **Subdomain Takeover** riski doğurur. |
| **`MX`** | E-posta sunucularını (*Mail Exchange*) belirtir. | Kullanılan e-posta altyapısını (Google Workspace, M365, kurum içi mail) açığa çıkarır. |
| **`NS`** | Yetkili ad sunucularını (*Name Servers*) listeler. | Zone Transfer (`AXFR`) testlerinin hedefleridir. |
| **`PTR`** | IP adresini alan adına çevirir (Ters DNS). | IP bloklarında gizli sunucu adlarını ve iç ağ isimlendirmelerini ortaya çıkarır. |
| **`SOA`** | Bölge (*zone*) yönetimsel bilgilerini (birincil NS, admin e-posta, seri no) içerir. | Birincil yetkili sunucuyu ve sorumlu e-posta adresini gösterir. |
| **`TXT`** | Serbest metin kayıtları (`SPF`, `DKIM`, `DMARC`, doğrulama tokenları). | Kurumun kullandığı SaaS araçlarını (Atlassian, Slack, AWS, Google vb.) ifşa eder. |
| **`SRV`** | Belirli servis, protokol ve portun hangi sunucuda çalıştığını tanımlar. | Active Directory (`_ldap._tcp`, `_kerberos._tcp`) veya SIP/XMPP servis keşfinde kullanılır. |
| **`SPF`** | E-posta göndermeye yetkili IP/sunucuları tanımlar (`TXT` içinde yazılır). | Eksik veya zayıf (`~all` / `+all`) SPF politikaları e-posta sahteciliğine (*spoofing*) olanak tanır. |

---

## 5. Pratik: Terminalden DNS Keşfi

HTB ve gerçek dünya keşif çalışmalarında `dig` ve `nslookup` temel araçlardır:

```bash
# Tüm yaygın kayıtları sorgulama
dig example.com A +short
dig example.com AAAA +short
dig example.com MX +short
dig example.com NS +short
dig example.com TXT +short

# Kök sunucudan itibaren tüm çözümleme zincirini adım adım izleme
dig +trace example.com

# Ters DNS (PTR) sorgusu
dig -x 8.8.8.8 +short

# Yetkili NS üzerinde yanlış yapılandırılmış Zone Transfer (AXFR) testi
dig axfr @ns1.example.com example.com
```

> [!TIP]
> **Yerel Testler İçin `/etc/hosts`:** Pentest laboratuvarlarında (ör. Hack The Box makinelerinde) DNS sunucusu olmadığında, alan adını IP ile manuel eşlemek için Linux'ta `/etc/hosts` (Windows'ta `C:\Windows\System32\drivers\etc\hosts`) dosyasına `10.10.10.10 target.htb` satırı eklenir. İşletim sistemi DNS sunucusuna gitmeden önce bu dosyaya bakar.
