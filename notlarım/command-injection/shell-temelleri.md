# Shell Temelleri

> **Neden önemli?** Command Injection'ı hem istismar etmeyi hem de savunmayı anlamak için komutları ve operatörleri bilmek gerekir.

## 1. Komutlar (Linux ↔ Windows)

| İş | Linux | Windows |
|---|---|---|
| Geçerli kullanıcı | `whoami`, `id` | `whoami` |
| Kullanıcı hesapları | | `net user` |
| Bilgisayar adı | `hostname` | `hostname` |
| Sistem bilgisi | `uname` | `systeminfo` |
| Ağ yapılandırması | `ifconfig` | `ipconfig` |
| Erişim testi | `ping` | `ping` |
| Listeleme | `ls` | `dir` |
| Dizin değiştirme | `cd` | `cd` |
| Mevcut dizin | `pwd` | |
| Dosya okuma | `cat` | `type` |
| Metin arama | `grep` | `findstr` |
| Dosya arama | `find` | |
| Dosya oluşturma / zaman damgası | `touch` | |
| Kopyalama | | `copy` |
| Silme | `rm` | `del` |
| İndirme / veri gönderme | `wget`, `curl` | |
| İzin / sahiplik | `chmod`, `chown` | |
| Yazdırma | `echo` | `echo` |
| Bekleme | `sleep` | `timeout` |
| PowerShell çalıştırma | | `powershell` |

*Boş hücre, belgede karşılığının verilmediğini gösterir.*

## 2. Operatörler

### Yönlendirme

| Operatör | Görevi | Örnek |
|---|---|---|
| `\|` | Çıktıyı diğer komuta girdi yapar | `ls \| grep "txt"` / `dir \| findstr "txt"` |
| `>` | Çıktıyı dosyaya yazar | `ls > output.txt` |
| `>>` | Dosyanın sonuna ekler | `echo "Log" >> log.txt` |
| `<` | Girdiyi dosyadan alır | `sort < input.txt` |

### Komut bağlama

| Amaç | Linux | Windows (cmd) |
|---|---|---|
| Sırayla çalıştır | `;` | `&` |
| İlki **başarılıysa** | `&&` | `&&` |
| İlki **başarısızsa** | `\|\|` | `\|\|` |
| Arka planda | `sleep 5 &` | `start /b timeout 5` |

⚠️ `&` Linux'ta arka plana atar, cmd'de ise komut ayırır.

### Komut değiştirme (Linux)
- `echo $(date)`: `date` çıktısı `echo`'ya argüman olur.
- ``files=`ls` ``: aynı mantık, eski yazım.

### Gruplama (Linux)
- `(ls)`: yeni bir **subshell**'de çalışır.
- `{ ls; }`: **mevcut** shell'de çalışır.

### Kaçış karakteri (Linux)
- `\` özel karakterin işlevini kaldırır: `echo \"Special text\"` tırnakları da yazdırır.

> **Belgede olmayan ek notlar:** cmd'de kaçış karakteri `^` işaretidir. Yeni Linux sistemlerinde `ifconfig` yerine çoğunlukla `ip a` kullanılır.

## 3. Kendini yokla
1. `;`, `&&` ve `||` arasındaki farkı tek bir örnek senaryoyla anlat.
2. `ping <girdi>` çalıştıran bir Linux uygulaması düşün. Hangi operatörlerle ikinci bir komut eklenebilir? Her biri hangi koşulda çalışır?
3. `(cd /tmp)` ile `{ cd /tmp; }` sonrasında `pwd` neden farklı sonuç verir? Önce tahmin et, sonra dene.
4. Komut çıktısı ekranda görünmüyorsa, komutun çalıştığını bu listeden hangi komutla anlayabilirsin?
