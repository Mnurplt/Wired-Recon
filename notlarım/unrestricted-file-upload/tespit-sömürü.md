# Unrestricted File Upload: Zafiyeti Tespit Etme ve İstismar

## 1. Zafiyeti Tespit Etme

Dosya yükleme sürecinin **düzgün kısıtlanıp kısıtlanmadığını** kontrol etmek ilk adımdır. Aşağıdaki belirtiler, dosya yükleme işlevinin güvensiz olduğuna işaret edebilir:

- Dosya türü doğrulaması **eksik veya yetersiz**.
- Yüklenen dosya adlarında ve yollarında **tehlikeli karakterler** bulunabiliyor.
- Dosya boyutu kontrolleri **eksik veya tamamen yok**.
- Yüklenen dosyalara **doğrudan erişilebiliyor ve çalıştırılabiliyor**.

## 2. Test Yöntemleri

### a) Dosya Türü Doğrulaması (File Type Validation)
- Farklı türde dosyalar yüklemeyi dene (ör. `.jpg`, `.php`, `.asp`, `.exe`).
- Sunucunun bu dosyaları kabul edip etmediğini kontrol et.

### b) Dosya İçeriği Doğrulaması (File Content Validation)
- İçeriği değiştirilmiş dosyalar yüklemeyi dene (ör. bir `.gif` dosyasının içine PHP kodu yerleştirmek).
- Sunucunun yüklenen dosyanın içeriğini nasıl işlediğini doğrula.

### c) MIME Türü Doğrulaması (MIME Type Validation)
- MIME türü değiştirilmiş dosyalar yüklemeyi dene (ör. bir `.php` dosyasının MIME türünü `image/jpeg` olarak ayarlamak).
- Sunucunun bu dosyaları kabul edip etmediğini kontrol et.

### d) Dosya Adı ve Yolu Doğrulaması (File Name and Path Validation)
- Dosya adında ve yolunda tehlikeli karakterler içeren dosyalar yüklemeyi dene (ör. `../../` gibi directory traversal karakterleri).
- Sunucunun bu dosyaları kabul edip doğru dizine kaydedip kaydetmediğini doğrula.

### e) Dosya Boyutu Doğrulaması (File Size Validation)
- Çok büyük dosyalar yüklemeyi dene.
- Sunucunun dosya boyutu sınırını nasıl uyguladığını ve büyük dosyaları kabul edip etmediğini kontrol et.

## 3. Örnek Saldırı: "File Manager" Uygulaması

### Uygulamayı İnceleme
- İncelenen uygulama: **"File Manager"** adlı bir dosya yöneticisi.
- Sayfadaki bir uyarı kutusu, izin verilen dosya formatlarının **gif, jpg, jpeg ve png** olduğunu belirtiyor.
- Ancak **backend kontrolleri** olası bir güvenlik zafiyetine işaret ediyor → Unrestricted File Upload zafiyetinin varlığı değerlendiriliyor.
- Uygulamanın işleyişini takip etmek için `.png` uzantılı bir resim dosyası yüklendi ve **yüklemenin başarılı olduğu** gözlemlendi.

### Zafiyeti Tespit Etme (İstismar Adımı)
- Zafiyeti doğrulamak ve istismar etmek için, `.php` uzantılı **web shell** gibi zararlı dosyalar yüklenmeye çalışıldı; bu sistemde yetkisiz işlemlere yol açabilir.
- Hedef sistem PHP ile yazıldığından, PHP kullanılarak **`cmd.php`** adında bir web shell dosyası hazırlandı. Kaynak kod:

```php
<?php
    if (isset($_GET['cmd'])) {
        system($_GET['cmd']);
    }
?>
```

- Shell dosyasının **hiçbir filtrelemeye takılmadan** sisteme başarıyla yüklendiği gözlemlendi → bu da Unrestricted File Upload zafiyetinin varlığını gösteriyor.
- Yüklenen dosyanın **yolu ekranda görüntülendi**; bu sayede, uygulamanın sahip olduğu izinlerle işletim sistemi üzerinde shell komutları çalıştırılabiliyor.

### Çalıştırılan Komutlar
- **`whoami`** → uygulamanın hangi kullanıcı izinleriyle çalıştığını gösterir, çalıştırıldı.
- **`pwd`** → mevcut çalışma dizinini gösterir, çalıştırıldı.
- **`ls`** → dizin içeriğini gösterir, çalıştırıldı.

## 4. Kaynak Kod Analizi

Unrestricted File Upload zafiyeti, dosya yükleme sürecinde **yeterli güvenlik kontrolü yapılmamasından** kaynaklanır. Bu zafiyet, saldırganların zararlı dosya yükleyip sunucuda komut çalıştırmasına veya hassas verilere erişmesine olanak tanır. Zafiyetin nedeni: dosya **türü, boyutu, uzantısı ve içeriği** için kritik doğrulamaların eksikliğidir.

### Zafiyetli Kod Örneği

Aşağıdaki PHP kodu, dosya türü, boyutu veya içeriği için **hiçbir güvenlik kontrolü yapmadan** dosya yükleme işlemi gerçekleştirir:

```php
<?php
    if( isset($_POST['submit']) ){

        $tmpName = $_FILES['input_image']['tmp_name'];
        $fileName = $_FILES['input_image']['name'];

        if(!empty($fileName)){
            if(!file_exists("uploads")){
                mkdir("uploads");
            }
    
            $uploadPath = "uploads/".$fileName;
    
            if( @move_uploaded_file($tmpName,$uploadPath) ){
                $status = "success";
                
            }else{
                $status = "unsuccess";
            }
        }else{
            $status = "empty";
        }
    }
?>
```

Bu kod, dosyayı **dosya türünü, MIME türünü veya dosya uzantısını doğrulamadan** yükler ve `uploads` dizinine kaydeder. Bu durum, sunucuda zararlı dosyaların yüklenip çalıştırılmasına izin verir.

### Güvenli Kod Örneği

Aşağıda, dosya yükleme sürecinde gerekli güvenlik kontrollerinin yapıldığı güvenli bir kod örneği verilmiştir:

```php
<?php
    if( isset($_POST['submit']) ){

        $allowedTypes = ['image/jpeg', 'image/png', 'image/gif']; // PROTECTION
        $allowedExtensions = ['jpg', 'jpeg', 'png', 'gif']; // PROTECTION

        $fileType = mime_content_type($_FILES['input_image']['tmp_name']);
        $tmpName = $_FILES['input_image']['tmp_name'];
        $fileName = basename($_FILES['input_image']['name']);
        $fileExtension = strtolower(pathinfo($fileName, PATHINFO_EXTENSION));
      
        $uploadPath = "uploads/" . $fileName;

        // Check if file type and extension are allowed
        if (in_array($fileType, $allowedTypes) && in_array($fileExtension, $allowedExtensions)) {
            // Check if file already exists
            if (file_exists($uploadPath)) {
                $status = "file_exists";
            } else {
                // Create uploads directory if not exists
                if (!file_exists("uploads")) {
                    mkdir("uploads", 0755);
                }

                // Move uploaded file to the uploads directory
                if (@move_uploaded_file($tmpName, $uploadPath)) {
                    $status = "success";
                } else {
                    $status = "unsuccess";
                }
            }
        } else {
            $status = "invalid_type_or_extension";
        }
    }
?>
```

### Bu Güvenli Örnekte Hangi Kontroller Var?

| Kontrol | Nasıl yapılıyor? |
|---|---|
| **Dosya Türü Doğrulaması** | `mime_content_type` fonksiyonu dosyanın MIME türünü doğrular; yalnızca belirli türlere (JPEG, PNG, GIF) izin verilir. |
| **Dosya Uzantısı Doğrulaması** | `pathinfo` fonksiyonu dosya uzantısını doğrular; yalnızca belirli uzantılara (jpg, jpeg, png, gif) izin verilir. |
| **Dosya Adı Doğrulaması** | `basename` fonksiyonu dosya adını temizler, directory traversal saldırılarına karşı korur. |
| **Dizin Doğrulaması** | `uploads` dizini yoksa oluşturulur ve dizin izinleri ayarlanır. |
| **Dosya Varlığı Doğrulaması** | Aynı isimde bir dosya zaten varsa uyarır ve işlemi iptal eder. |
| **Güvenli Dosya İşleme** | `move_uploaded_file` fonksiyonu dosyayı belirtilen dizine güvenli bir şekilde taşır. |

> Bu kontroller, sunucuda zararlı dosyaların yüklenip çalıştırılmasını önlemeye yardımcı olur.

## Hızlı Özet

- **Tespit:** Tür/içerik/MIME/ad-yol/boyut doğrulamalarının her biri ayrı ayrı test edilir.
- **İstismar örneği:** İzin verilen görünse de (gif/jpg/jpeg/png) backend kontrolsüzse, `.php` web shell yüklenip `system($_GET['cmd'])` ile komut çalıştırılabilir.
- **Zafiyetli kodun eksiği:** Tür, boyut, uzantı, içerik kontrolü yok.
- **Güvenli kodun eklediği 6 kontrol:** MIME türü, uzantı, dosya adı (basename), dizin varlığı, dosya varlığı, güvenli taşıma (move_uploaded_file).
