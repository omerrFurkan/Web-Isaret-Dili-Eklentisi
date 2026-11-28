# Katkı Rehberi

Bu proje iki parçadan oluşur:

1. **Blender pipeline** (`scripts/`, `export/`) — rig optimizasyonu, TİD animasyon klipleri ve GLB export.
2. **Web widget** (`web/`, `harfler/`) — Three.js tabanlı yüzen panel ve harf harf video oynatma.

## Geliştirme ortamı

- Blender 4.x / 5.x (script'ler `bpy` ile çalışır)
- Python 3.11+ (Blender içindeki Python)
- Web demosu için statik sunucu:

  ```bash
  python -m http.server 8000
  ```

  Ardından `http://localhost:8000/web/demo.html` adresini açın.

## Yeni TİD işareti ekleme

1. `scripts/03_make_actions.py` içine yeni bir Action ekleyin (ör. `TID_...`).
2. `scripts/04_export_glb.py` ile `export/avatar_tid.glb` dosyasını yeniden üretin.
3. Harf/işaret videosu ekliyorsanız `harfler/` klasörüne ilgili dosyayı koyun ve `web/avatar-widget.js` içindeki eşlemeyi güncelleyin.
4. `web/demo.html` ile masaüstü ve mobilde test edin.

## PR kontrol listesi

- [ ] Blender betikleri idempotent (tekrar çalıştırınca aynı sonucu verir)
- [ ] GLB dosyası makul boyutta ve Draco sıkıştırmalı
- [ ] Widget klavye ile kullanılabilir
- [ ] `prefers-reduced-motion` destekleniyor
- [ ] WCAG 2.1 AA kontrast ve odak stilleri korunuyor
- [ ] README ve ilgili dokümantasyon güncel

## Lisans

Katkılarınız [MIT](./LICENSE) lisansı kapsamında kabul edilir. ReadyPlayerMe avatarı ve harf videoları kendi lisanslarına tabidir.
