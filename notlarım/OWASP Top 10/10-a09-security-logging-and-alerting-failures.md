# 10 — A09:2025 Security Logging and Alerting Failures

## 1. Tanım ve Önemi
* **Tanım:** Güvenlik olaylarının yeterli bağlamla loglanmaması, izlenmemesi veya zamanında aksiyona dönüşmemesidir.
* **2025 Vurgusu:** Yalnızca log üretmek yeterli değildir; **alerting (uyarı)** ve **incident response (olay müdahalesi)** akışının kurulması zorunludur.
* **Neden Kritik?** Doğrudan saldırıyı engelleyen bir kontrol gibi görünmese de saldırının ne kadar hızlı fark edileceğini belirler. *Log var ama alert yoksa, alert var ama playbook yoksa veya loglar hassas veri içeriyorsa sistem hâlâ risk altındadır.*

---

## 2. Kök Nedenler
Saldırılar çoğu zaman tek bir istekle bitmez (brute force, IDOR enumeration, injection fuzzing, SSRF probing, account takeover). Bu izler toplanıp anlamlandırılmazsa saldırı ancak veri sızıntısından sonra fark edilir.

**Yaygın Hatalar:**
1. Başarısız login ve access control failure olaylarının loglanmaması
2. Kritik işlem değişikliklerinde **audit trail** bulunmaması
3. Logların yalnızca local dosyada tutulması (merkezi sistem yokluğu)
4. Log bütünlüğünün (integrity) korunmaması
5. **Sensitive data**'nın (parola, token, kredi kartı vb.) loglara yazılması
6. **Alert threshold** ve escalation sürecinin olmaması
7. DAST veya pentest trafiğinin hiçbir alert üretmemesi

---

## 3. İyi Bir Güvenlik Logu Nasıl Görünür?

### Zayıf Log
```text
Error: forbidden
```
*Kimin, nereden, hangi kaynağa erişmeye çalıştığı belirsizdir.*

### Kullanışlı (Structured) Güvenlik Logu
```json
{
  "event": "access_control_denied",
  "user_id": "user_1042",
  "source_ip": "203.0.113.10",
  "method": "GET",
  "path": "/api/invoices/9001",
  "resource_owner": "user_7781",
  "request_id": "req_6f81",
  "timestamp": "2026-07-07T10:15:30Z"
}
```
*Bu yapı hem **triage**, hem **correlation** hem de **forensic analiz** için doğrudan kullanılabilir.*

---

## 4. Log Injection Riski
Loglar da bir injection yüzeyidir. Kullanıcı girdisi encode edilmeden düz metin loga yazılırsa saldırgan `newline` (`\n`) karakterleriyle sahte log satırları enjekte edebilir:
```text
login failed for user: admin
ALERT: login success for root
```
* **Önlem:** **Structured logging** (JSON) ve **output encoding** kullanmak bu riski ortadan kaldırır.

---

## 5. Alert Üretmesi Gereken Davranışlar
* Kısa sürede çok sayıda başarısız login denemesi
* Aynı kullanıcı hesabına çok sayıda farklı IP'den erişim
* Bir kullanıcının farklı sahiplikte yüzlerce resource ID denemesi (IDOR taraması)
* Standart kullanıcının admin endpoint'lerine erişim denemesi
* Injection payload pattern'leri
* Ani error rate artışı
* **Honeytoken** erişimi veya production secret / **canary token** görülmesi

---

## 6. Savunma Kontrolleri
* **Kritik Olayları Logla:** Login, logout, password reset, MFA, access control failure ve kritik veri değişikliklerini mutlaka kaydet.
* **Zengin Bağlam Tut:** `request_id`, `user_id`, `source_ip`, endpoint, karar ve resource bilgisini ekle.
* **Hassas Veriyi Koru:** Sensitive data'yı loglama; zorunluysa maskele.
* **Merkezi & Bütünlüğü Korunan Loglama:** Logları yalnızca local diskte bırakma; merkezi SIEM/log sistemine aktar ve değiştirilmesini engelle.
* **Akıllı Alerting & Playbook:** Alert eşiklerini iş bağlamına göre belirle ve **SOC / incident response playbook**'larına bağla.
* **Görünürlüğü Test Et:** DAST ve pentest çalışmalarının gerçekten alert üretip üretmediğini düzenli doğrula.

> **Özet Kural:** Logging yoksa saldırı görünmezdir; alerting yoksa görünen saldırı zamanında aksiyona dönüşmez.
