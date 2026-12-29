# Unrestricted File Upload: Shell Temelleri

## Neden Gerekli?

Farklı işletim sistemlerinde yaygın kullanılan shell komutlarını ve operatörlerini bilmek, Unrestricted File Upload saldırılarına karşı **savunma** yapmak ve bu zafiyeti **istismar** edebilmek için kritiktir.

## 1. Linux ve Windows Karşılıkları

| Amaç | Linux | Windows |
|---|---|---|
| Mevcut kullanıcının adını gösterir | `whoami` | `whoami` |
| Sistemin host adını gösterir | `hostname` | `hostname` |
| Ağ yapılandırmasını ve durumunu gösterir | `ifconfig` | `ipconfig` |
| Belirtilen IP veya host adına veri gönderir | `ping` | `ping` |
| Kullanıcı bilgisi | `id` (kullanıcı/grup ID bilgisi) | `net user` (hesapları gösterir veya yönetir) |
| İşletim sistemi / sistem bilgisi | `uname` | `systeminfo` |
| Dizin içeriğini listeler | `ls` | `dir` |
| Çalışma dizinini değiştirir | `cd` | `cd` |
| Dosya içeriğini ekrana yazar | `cat` | `type` |
| Metin veya değişken içeriğini ekrana yazar | `echo` | `echo` |
| Silme | `rm` (dosya veya dizin) | `del` (dosya) |
| Dosyada belirli bir deseni arar | `grep` | `findstr` |
| Belirtilen süre bekler | `sleep` | `timeout` |

## 2. Yalnızca Linux Listesinde Olanlar

| Komut | İşlevi |
|---|---|
| `pwd` | Bulunulan çalışma dizinini gösterir |
| `touch` | Boş dosya oluşturur veya dosyanın zaman damgasını günceller |
| `find` | Dizin yapısı içinde dosya veya dizin arar |
| `wget` | Belirtilen URL'den dosya indirir |
| `curl` | URL'den veri alır veya URL'ye veri gönderir |
| `chmod` | Dosya izinlerini değiştirir |
| `chown` | Dosya veya dizin sahipliğini değiştirir |

## 3. Yalnızca Windows Listesinde Olanlar

| Komut | İşlevi |
|---|---|
| `copy` | Dosya veya dizin kopyalar |
| `powershell` | Windows PowerShell'de komut çalıştırır |

## Karıştırma

- `ifconfig` (Linux) ↔ `ipconfig` (Windows)
- `grep` ↔ `findstr`: dosya **içinde** metin arar. `find` (Linux) ise dosya veya dizinin **kendisini** arar.
- `cat` ↔ `type`
- `sleep` ↔ `timeout`

## Ek Not (makalede yok)

Güncel birçok Linux dağıtımında `ifconfig` kurulu gelmeyebilir. Bu durumda `ip a` kullanılır.
