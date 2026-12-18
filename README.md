# beaconing-bak

Bağlantı kayıtlarındaki zaman damgalarından kaynak-hedef çiftlerinin periyodikliğini ölçer (aralık sapma katsayısı); C2 beacon avı için ön eleme. Salt okunur; yalnızca Python standart kütüphanesi.

## Kullanım

```
python beaconingbak.py samples/ornek.csv
python beaconingbak.py samples/ornek.csv --rapor
```

Çıkış kodu: `0` YÜKSEK bulgu yok, `1` YÜKSEK bulgu var, `2` dosya okunamadı.

## Neye bakar?

| Seviye | Bulgu |
|---|---|
| YÜKSEK | En az 6 olayda aralık sapma katsayısı < 0.10 (çok düzenli, C2 beacon şüphesi) |
| ORTA | Sapma katsayısı < 0.25 (jitter'lı beacon olasılığı) |
| DÜŞÜK | Çift için yetersiz örnek |

## Güvenlik notları

- Dosya yalnızca okunur; hiçbir şey çalıştırılmaz ya da ağa gönderilmez; en fazla 1 MB.
- Çıktıdaki içerik kontrol karakterlerinden temizlenir ve kısaltılır.
- Örnek dosyalar sahtedir; IP/alan adları belge amaçlı aralıklardandır.

## Sınırlar

Satır biçimi: zaman,kaynak,hedef (zaman ISO-8601 ya da epoch). Meşru periyodik trafik (NTP, sağlık kontrolü) yanlış alarm verebilir; allowlist ile eleyin. En fazla 20000 satır.

## Test

```
python -m unittest discover -s tests
```
