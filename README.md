# Türk İşaret Dili (TİD) 3D Avatar Pipeline + Web Widget

Bu proje, Türkiye'deki kurumsal web siteleri ve üniversiteler için geliştirilen erişilebilirlik widget'ına entegre edilecek **Türk İşaret Dili animasyonları yapan 3D avatar pipeline**'ını ve **yüzen web widget**'ını içerir.

---

## Proje Yapısı

```
isaret dili/
├── scripts/                    # Blender Python (bpy) otomasyon betikleri
│   ├── 01_mcp_check.py        # BlenderMCP socket bağlantı testi
│   ├── 02_rig_optimize.py     # ReadyPlayerMe rig low-poly optimizasyonu
│   ├── 03_make_actions.py     # TİD NLA Action klipleri üretimi
│   └── 04_export_glb.py       # Web uyumlu GLB export (Draco + baked animasyon)
├── export/
│   └── avatar_tid.glb         # Üretilen 3D avatar + animasyonlar (GLB)
├── harfler/                   # Harf bazlı işaret dili videoları (32 harf + default)
│   ├── A/A-1.mp4  ...  Z/Z-1.mp4
│   └── default/default-1.mp4  # Boşta dönecek varsayılan video
└── web/                       # Yüzen widget (Three.js + vanilla JS)
    ├── avatar-widget.js       # Ana widget mantığı
    ├── avatar-widget.css      # Stil dosyası (WCAG 2.1 AA)
    ├── avatar-drag.js         # Sürükleme mantığı (bağımsız modül)
    └── demo.html              # Demo sayfası
```

---

## Pipeline: Blender'dan Web'e

### 1. Rig Optimizasyonu (`02_rig_optimize.py`)
- ReadyPlayerMe GLB içe aktarılır
- Gövde **Decimate (ratio ~0.5)** → ~15k üçgen hedefi
- **El ve kafa vertex grupları korunur** (işaret dili için kritik)
- Gereksiz kemikler silinir: `twist`, `aux`, `correct`, `_end`, `.001` kopyaları
- Materyaller `Principled BSDF` + `OPAQUE` (Alpha Blend kapalı), tek atlas notu bırakılır
- Idempotent: tekrar çalıştırınca işlemler atlanır

### 2. TİD Animasyon Klipleri (`03_make_actions.py`)
Dört bağımsız **Action** + NLA strip:
| Action | Frame | Açıklama |
|--------|-------|----------|
| `TID_Merhaba` | 60 | El sallama + ağız açıklığı shape-key |
| `TID_Tesekkurler` | 60 | Eller göğüs + baş eğik |
| `TID_KabulEt` | 60 | Baş aşağı-yukarı onay |
| `TID_Idle` | 120 | Nefes döngüsü (loop) |

- 30 FPS, 60 frame standart (Idle 120)
- İnterpolasyon: `BEZIER` + `AUTO_CLAMPED` (temas kareleri `CONSTANT`)
- Shape-key desteği: `kas_cat`, `agiz_acik`, `bas_egik` (varsa keylenir)
- `Fake User` + `NLA Push Down` → export'ta her strip ayrı klip

### 3. GLB Export (`04_export_glb.py`)
```python
bpy.ops.export_scene.gltf(
    export_format="GLB", export_yup=True, export_apply=True,
    export_animations=True, export_nla_strips=True,
    export_force_sampling=True, export_optimize_animation_size=True,
    export_draco_mesh_compression_enable=True,
    export_skins=True, export_materials="EXPORT", export_image_format="AUTO"
)
```
Çıktı: `export/avatar_tid.glb` (~20-50 KB test rig'i, gerçek RPM ~1-3 MB)

---

## Web Widget: `web/avatar-widget.js`

### Özellikler
- **Yüzen panel**: Sağ altta başlar, solundaki 🤟 butonuyla açılır
- **Sürüklenebilir**: Video sahnesinden tutunça taşınır (düğmeler hariç)
- **Harf harf oynatma**: Seçilen metin → harfler sırayla `harfler/HARF/HARF-1.mp4` ile oynar
- **Varsayılan video**: Boşta `harfler/default/default-1.mp4` döngüde döner
- **Kontroller**: Oynat/Duraklat (▶/⏸), Baştan (⟲), Hız (x1.0/1.2/1.5/2.0), Beğen/Beğenme, Mesaj, Kapat
- **WCAG 2.1 AA**: 44px dokunma hedefleri, `aria-*`, `aria-live`, `focus-visible`, `prefers-reduced-motion`

### Akış
1. Kullanıcı sayfada metin seçer
2. Solundaki 🤟 butonuna basar → panel açılır
3. **Boşta** → default video döngüde oynar
4. **Seçim varsa** → harf videoları sırayla oynar (kelime arası 450ms, harf arası 120ms duraklama)
5. **Okuma biter** → tekrar default video döngüsüne döner
6. Hız butonları videoya + 3D animasyona anında uygulanır (`playbackRate` + `defaultPlaybackRate`)

### API
```js
AvatarWidget.speak('Merhaba dünya')     // Metni harf harf kuyruğa alır
AvatarWidget.play()                      // Oynat
AvatarWidget.pause()                     // Duraklat
AvatarWidget.restart()                   // Baştan oynat (seçim varsa ondan)
AvatarWidget.setSpeed(1.5)               // Hız değiştir (1.0/1.2/1.5/2.0)
AvatarWidget.close() / AvatarWidget.open() // Panel kapat/aç
```

---

## Çalıştırma

### 1. Blender Pipeline (model hazırlık)
```powershell
# Blender 4.x/5.x kurulu olmalı
Set-Location "C:\Users\Aaa\Desktop\isaret dili"

# 1) Rig optimizasyonu (RPM GLB dosyasını argüman verin)
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python "scripts\02_rig_optimize.py" -- "avatar.glb"

# 2) Blender'ı normal açın, Scripting sekmesinden sırayla çalıştırın:
#    scripts\03_make_actions.py  (sahnede TID_Rig seçili olmalı)
#    scripts\04_export_glb.py
# Çıktı: export/avatar_tid.glb
```

### 2. Web Widget (demo)
```powershell
# Proje KÖKÜNDEN sunulmalı (harfler/ klasörü web/ dışında)
Set-Location "C:\Users\Aaa\Desktop\isaret dili"
python -m http.server 8000
```
Tarayıcıda: `http://localhost:8000/web/demo.html` → **Ctrl+F5**

> **Not:** `file://` protokolü importmap ve GLB/video yüklemesini engeller. Mutlaka `http://localhost` ile test edin.

---

## Entegrasyon (Mevcut Siteye)

Sitenizde zaten `#engelsizPanel .engelsiz-panel .videos-container` yapısı varsa, widget **o container'ın içine** kendini yerleştirir. Ekstra HTML yazmanıza gerek yok.

```html
<!-- Sayfanıza ekleyin (sıra önemli) -->
<link rel="stylesheet" href="/web/avatar-widget.css">
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module" src="/web/avatar-widget.js"></script>
```

Widget otomatik:
- `#engelsizPanel .videos-container` veya `#engelsizPanel .engelsiz-panel .videos-container` bulur
- İçine panel + video + kontrolleri yerleştirir
- Sol altta 🤟 açma butonu ekler
- `AvatarWidget` global nesnesini açar

### Otomatik seçim dinleme
Panel açıkken kullanıcı yeni bir metin seçerse 600 ms debounce sonrası `speak()` tetiklenir.

---

## Erişilebilirlik (WCAG 2.1 AA)

| Kriter | Uygulama |
|--------|----------|
| 1.4.3 Contrast | Lacivert/beyaz ≥ 4.5:1, butonlar 44px |
| 2.1.1 Keyboard | Tüm kontroller `tabindex`, `Enter/Space` ile çalışır |
| 2.4.7 Focus Visible | 3px mavi outline (`:focus-visible`) |
| 1.3.1 Info & Relationships | `role`, `aria-label`, `aria-pressed`, `aria-live` |
| 2.3.3 Animation | `prefers-reduced-motion: reduce` → 3D durur, video sessizce durur |

---

## GitHub'a Push

```powershell
Set-Location "C:\Users\Aaa\Desktop\isaret dili"
git init
git add .
git commit -m "TİD 3D Avatar Pipeline + Web Widget: Blender bpy scripts (rig optimize, NLA actions, GLB export) + Three.js floating widget with letter-by-letter video playback, default video loop, drag, WCAG 2.1 AA"
git branch -M main
git remote add origin https://github.com/<KULLANICI_ADI>/<REPO_ADI>.git
git push -u origin main
```

> `<KULLANICI_ADI>` ve `<REPO_ADI>`'ni kendi GitHub hesabınıza göre değiştirin.

---

## Lisans
MIT — Blender betikleri ve widget kodu serbestçe kullanılabilir. ReadyPlayerMe avatar ve harf videoları kendi lisanslarına tabidir.