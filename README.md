# KitapNerede.com - Modern Yayın Öncesi Sürüm

Bu sürüm Flask ile hazırlanmış çalışan ilk yayın öncesi web uygulamasıdır.

## Çalıştırma

```bash
pip install -r requirements.txt
python app.py
```

Tarayıcı:

```text
http://127.0.0.1:5000
```

## Admin Girişi

```text
E-posta: admin@kitapnerede.com
Şifre: Admin123!
```

## Bu sürümde öne çıkanlar

- Mobil uyumlu ana sayfa ve kitap kartları
- Şehir / ilçe filtreleme
- Satılık kitapta fiyat zorunluluğu
- Bağış kitabında fiyatı otomatik kapatma
- Profilim alanında sol sidebar: Mesajlar, Kitaplarım, Favoriler, Ayarlar
- Instagram tarzı daha anlaşılır mesaj listesi
- Kitap şikayet etme butonu
- Admin panelinde bekleyen şikayetleri görme
- Orta, sol ve sağ reklam panoları
- Her reklam için görsel, başlık, açıklama, link, sıra ve saniye bazlı dönme süresi
- Normal kullanıcıya istatistik göstermeme
- Kitabı yayından kaldırma düzeltmesi

## Yayın öncesi not

Gerçek yayına geçerken SECRET_KEY ortam değişkeni ayarlanmalı ve SQLite yerine PostgreSQL gibi sunucu veritabanı tercih edilmelidir.
