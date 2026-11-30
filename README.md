# Haftalık MAR & YZ Notu

Havayolu perakendeciliği (NDC, offer/order, dinamik fiyat, kişiselleştirme), yapay zeka, yeni gelir modelleri ve ortaklıklar üzerine haftalık Türkçe not.

- `full.md` — Claude Docs'taki ana belgenin Markdown dışa aktarımı (kaynak).
- `build.py` — `full.md`'den `docs/` altındaki statik siteyi üretir: `python3 build.py` (gerekli: `pip install markdown`).
- `docs/` — GitHub Pages'in yayınladığı site (Settings → Pages → Branch: `main`, klasör: `/docs`).

Yeni hafta eklendiğinde: `full.md`'yi güncelle, `python3 build.py`, commit, push.
