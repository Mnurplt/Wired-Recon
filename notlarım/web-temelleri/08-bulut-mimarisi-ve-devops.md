# 08 — Bulut Mimarisi, Konteynerler ve DevOps (CI/CD)

> [!NOTE]
> **Modül Hedefi:** Modern web uygulamalarının barındırıldığı **bulut servis modellerini** (`IaaS`, `PaaS`, `SaaS`), **Docker / Kubernetes / Mikroservis** ekosistemini, **DevOps & CI/CD** boru hatlarını ve bulut tabanlı altyapıların **güvenlik / saldırı yüzeyini** kavramak.

---

## 1. Bulut Mimarisi (*Cloud Architecture*) Nedir?

**Bulut bilişim**, sunucu, depolama, veritabanı, ağ ve yazılım gibi bilgi işlem kaynaklarının fiziksel donanım yatırımı gerektirmeden internet üzerinden isteğe bağlı (*on-demand*) ve ölçeklenebilir biçimde sunulmasıdır.

* **Kısa Tarihçe:** Kavram 1960'lara dayansa da asıl dönüşüm 2000'lerde gerçekleşti. **2006 yılında AWS'nin EC2** (*Elastic Compute Cloud*) servisini başlatmasıyla modern bulut dönemi açıldı; ardından **Google Cloud (GCP)** ve **Microsoft Azure** ekosisteme katıldı.
* **Temel Avantajlar:** Otomatik ölçeklendirme (*auto-scaling*), yük dengeleme (*load balancing*), yüksek erişilebilirlik (*high availability*), hata toleransı, felaketten kurtarma ve kullandığın kadar öde (*pay-as-you-go*) modeli.

---

## 2. Bulut Servis Modelleri (IaaS, PaaS, SaaS)

Bulut modelleri, **altyapı yönetim sorumluluğunun** kullanıcı ile bulut sağlayıcı arasında nasıl paylaşıldığına göre üçe ayrılır (*Shared Responsibility Model*):

```mermaid
flowchart LR
    IAAS["IaaS<br/>Sunucu · Ağ · Disk<br/>(AWS EC2 · Azure VM)"] --> PAAS["PaaS<br/>Uygulama Platformu<br/>(Heroku · App Engine)"]
    PAAS --> SAAS["SaaS<br/>Hazır Yazılım<br/>(Office 365 · Workspace)"]

    style IAAS fill:#1e3a8a,stroke:#60a5fa,color:#ffffff
    style PAAS fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style SAAS fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

| Model | Sağlayıcı Ne Yönetir? | Kullanıcı Ne Yönetir? | Popüler Örnekler |
| :--- | :--- | :--- | :--- |
| **IaaS** (*Infrastructure as a Service*) | Fiziksel donanım, sanallaştırma, ağ, depolama | İşletim sistemi, yamalar, çalışma zamanı, uygulama, veri | AWS EC2, Azure Virtual Machines, Google Compute Engine |
| **PaaS** (*Platform as a Service*) | Donanım + İşletim sistemi + Runtime + Ölçekleme | Yalnızca uygulama kodu ve uygulama verisi | Heroku, Google App Engine, Azure App Services |
| **SaaS** (*Software as a Service*) | Uygulama dahil tüm altyapı ve bakım | Yalnızca kullanıcı hesapları, roller ve içerik | Google Workspace, Salesforce, Microsoft Office 365 |

### Bulut Dağıtım Modelleri
* **Kamu Bulutu (*Public Cloud*):** İnternet üzerinden sunulan, fiziksel kaynakların birden fazla müşteri (*multi-tenant*) arasında izole biçimde paylaşıldığı model (AWS, Azure, GCP).
* **Özel Bulut (*Private Cloud*):** Tek bir kuruma ayrılmış altyapı; yüksek regülasyon, uyumluluk ve veri egemenliği gerektiren yapılarda tercih edilir.
* **Hibrit Bulut (*Hybrid Cloud*):** Kamu ve özel bulutun birlikte kullanılması; hassas veriler özel bulutta tutulurken yoğun trafik gerektiren servisler kamu bulutunda çalıştırılır.

---

## 3. Modern Bulut Teknolojileri: Docker, Kubernetes ve Mikroservisler

Modern web uygulamaları artık tek bir büyük sunucu yerine hafif konteynerler ve bağımsız servisler halinde dağıtılır:

```mermaid
flowchart LR
    M["Mikroservisler<br/>(Bağımsız API'ler)"] --> D["Docker<br/>(Konteyner Paketleme)"]
    D --> K["Kubernetes<br/>(Orkestrasyon & Ölçekleme)"]

    style M fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style D fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style K fill:#4338ca,stroke:#818cf8,color:#ffffff
```

### Docker (Konteynerizasyon)
* Uygulamaları ve tüm bağımlılıklarını (kod, runtime, sistem kütüphaneleri) hafif, taşınabilir ve izole **konteynerler** içinde paketler.
* Sanal makinelerin aksine ayrı bir işletim sistemi çekirdeği (*kernel*) çalıştırmaz; **ana makinenin çekirdeğini paylaşır** ancak süreç/dosya sistemi düzeyinde izole kalır. Bu sayede saniyeler içinde başlar ve geliştirme ortamından üretime birebir tutarlılık sağlar.
* **Kullanım Alanları:** Uygulama izolasyonu, mikroservis dağıtımı, CI/CD test ortamları, çoklu bulut taşınabilirliği.

### Kubernetes (K8s — Konteyner Orkestrasyonu)
* Çok sayıda konteynerin birden fazla makine (**Node**) üzerinde oluşan bir kümede (**Cluster**) otomatik olarak dağıtılmasını, ölçeklenmesini ve yönetilmesini sağlayan açık kaynaklı orkestrasyon platformudur.
* **Temel Yetenekler:** Yük dengeleme, otomatik ölçeklendirme (*autoscaling*), kesintisiz sürüm güncelleme (*rolling updates*) ve çöken konteynerleri otomatik yeniden başlatma (*self-healing*).

### Mikroservis Mimarisi (*Microservices*)
* Büyük bir monolitik uygulama yerine, her biri tek bir işlevden sorumlu (ör. `auth-service`, `payment-service`, `order-service`) bağımsız servislerin **API'ler** aracılığıyla haberleştiği mimaridir.
* Her mikroservis kendi veritabanına ve bağımlılıklarına sahip olabilir; ekipler birbirini bloklamadan bağımsız geliştirme, test ve ölçekleme yapabilir.

---

## 4. DevOps ve CI/CD Süreçleri

### DevOps
* Yazılım geliştirme (**Dev**) ile BT operasyonları (**Ops**) arasındaki duvarları kaldırarak yazılımın daha hızlı, otomatik ve güvenilir biçimde üretilip dağıtılmasını hedefleyen kültür ve pratikler bütünüdür.
* **Altyapıyı Kod Olarak Yönetme (*IaC — Infrastructure as Code*):** Sunucu ve ağ yapılandırmaları manuel tıklamalar yerine `Terraform`, `Ansible` gibi kod dosyalarıyla versiyonlanır.

### Sürekli Entegrasyon ve Sürekli Dağıtım (CI/CD)
* **CI (*Continuous Integration*):** Geliştiricilerin kod değişikliklerini düzenli olarak merkezi repoya birleştirmesi ve her commit'te otomatik derleme, linter ve testlerin çalışması.
* **CD (*Continuous Deployment / Delivery*):** Testlerden başarıyla geçen kodun otomatik olarak konteyner imajına dönüştürülüp staging/üretim ortamına dağıtılması.

```mermaid
flowchart LR
    C["Kod & Commit"] --> B["CI: Build & Test"]
    B --> I["Docker Image"]
    I --> D["CD: Otomatik Dağıtım<br/>(K8s / Bulut)"]

    style C fill:#0369a1,stroke:#38bdf8,color:#ffffff
    style B fill:#b45309,stroke:#fbbf24,color:#ffffff
    style I fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    style D fill:#6d28d9,stroke:#a78bfa,color:#ffffff
```

---

## 5. Pentest & Güvenlik Perspektifi (Bulut ve Konteyner Saldırı Yüzeyi)

Bulut ve konteyner mimarisi operasyonel hız kazandırırken yeni ve yüksek etkili güvenlik riskleri de getirir:

> [!WARNING]
> **En Yaygın Bulut & Konteyner Zafiyetleri:**
> * **Yanlış Yapılandırılmış Depolama (*Public Buckets*):** Herkese açık bırakılmış AWS S3 / Azure Blob / GCP Bucket'lar üzerinden hassas yedek ve veri sızıntıları.
> * **SSRF → Bulut Metadata Servisi (`169.254.169.254`):** Bir web uygulamasındaki SSRF zafiyeti aracılığıyla bulut metadata uç noktasından geçici **IAM kimlik bilgileri** çalınabilir *(IMDSv2 kullanımı bu riski ciddi ölçüde azaltır)*.
> * **Docker Güvenliği:** Konteynerin `--privileged` modda çalışması veya `/var/run/docker.sock` soketinin konteyner içine bağlanması, saldırganın ana sunucuya çıkmasına (**Container Escape**) yol açar. İnternete açık `2375` portu doğrudan root erişimi demektir.
> * **CI/CD & Tedarik Zinciri:** Pipeline dosyalarına veya Docker imaj katmanlarına gömülen API anahtarları/parolalar (*hardcoded secrets*) repodan veya imaj geçmişinden kolayca sızar.

---

## 6. Pratik Terminal Komutları

```bash
# Çalışan Docker konteynerlerini ve açık portları listeleme
docker ps -a

# Bir Docker imajının katman geçmişinde unutulmuş ortam değişkeni / sır kontrolü
docker history --no-trunc <IMAGE_NAME>

# Kubernetes kümesinde çalışan pod ve servisleri inceleme
kubectl get pods,svc -A

# AWS EC2 örneğinde metadata servisini test etme (IMDSv1 — yalnızca yetkili testlerde)
curl -s http://169.254.169.254/latest/meta-data/
```
