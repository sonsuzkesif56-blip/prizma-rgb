<p align="center">
  <img src="prizma.png" width="128" alt="Prizma logo">
</p>

# Prizma

Klavye ve fare ışıklarını tek pencereden kontrol eden, [OpenRGB](https://openrgb.org) ile çalışan basit bir Windows uygulaması.

Prizma, aygıtların kendi donanım ışık modlarını (Sabit, Nefes, Gökkuşağı vb.) Türkçe isimlerle listeler; renk ve mod seçince hemen uygular. Animasyonları aygıtın kendisi oynattığı için akıcıdır.

## Özellikler

- Klavye ve fare için ayrı sekmeler, her biri için ayrı mod ve renk
- Aygıtın kendi ışık modları, Türkçe isimlerle
- Hazır renk paleti ve istediğin rengi seçme
- Koyu, sarı vurgulu arayüz

## Denenen aygıtlar

- Gamepower Ogre RGB 60M (klavye)
- ASUS TUF Gaming M3 Gen II (fare)

OpenRGB'nin desteklediği diğer aygıtlarda da çalışabilir, ama denenmedi.

## Kurulum

1. [Python](https://www.python.org/downloads/) kur (kurarken **Add Python to PATH** kutusunu işaretle).
2. [OpenRGB](https://openrgb.org)'yi kur ve aç. Aygıtların OpenRGB'de görünüyor olması gerekir. OpenRGB açık kalmalı ve SDK sunucusu çalışıyor olmalı (varsayılan adres `127.0.0.1:6742`).
3. Bu projeyi indir (yeşil **Code** düğmesi, ardından **Download ZIP**) ve klasöre çıkar.
4. Komut satırında (cmd) klasörün içindeyken:

```
pip install -r requirements.txt
python prizma.py
```

## Sorun giderme

- **"BAĞLI DEĞİL" yazıyor:** OpenRGB açık mı? SDK sunucusu çalışıyor mu?
- **Fare veya klavye "YOK" görünüyor:** Aygıt OpenRGB'nin Devices sekmesinde listeleniyor mu? Listelenmiyorsa Prizma da kontrol edemez. Üreticinin kendi yazılımı (ör. Armoury Crate) açıksa kapatmayı dene.
- **Bir mod İngilizce görünüyor:** Çevirisi eklenmemiş olabilir. `prizma.py` içindeki `MOD_ADLARI` sözlüğüne ekleyebilirsin.

## English

Prizma is a small Windows app that controls keyboard and mouse lighting through [OpenRGB](https://openrgb.org). It lists each device's built-in lighting modes (with Turkish names) and applies the mode and color you pick. Install Python and OpenRGB, make sure your devices show up in OpenRGB with its SDK server running, then run `pip install -r requirements.txt` and `python prizma.py`.

## Not

Bu proje bağımsızdır; OpenRGB, ASUS, Gamepower veya başka bir üreticiyle bağlantısı ya da onların onayı yoktur. Marka adları ilgili sahiplerine aittir.
