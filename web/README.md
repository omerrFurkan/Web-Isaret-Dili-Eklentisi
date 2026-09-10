# 3D İşaret Dili Widget (prototip)

`#engelsizPanel > .engelsiz-panel > .videos-container` içine gömülen yüzen 3D çevirmen. Bağımlılıksız (Three.js CDN hariç).

## Entegrasyon

```html
<link rel="stylesheet" href="web/avatar-widget.css">
<script type="importmap">
{ "imports": {
  "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
  "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
} }
</script>
<div id="engelsizPanel"><div class="engelsiz-panel"><div class="videos-container"></div></div></div>
<script type="module" src="web/avatar-widget.js"></script>
```

GLB yolu: `export/avatar_tid.glb` (widget `../export/avatar_tid.glb` bekler). Klip adları: `TID_Merhaba`, `TID_Tesekkurler`, `TID_KabulEt`, varsayılan loop `TID_Idle`.

## Kullanım

```js
AvatarWidget.speak('Merhaba teşekkürler'); // kuyruğa alır, 0.3sn crossfade
AvatarWidget.setSpeed(1.5);
AvatarWidget.restart(); // baştan oynat
```

GLB yüklenemezse harf + varsayılan videolar sahneyi doldurur (yedek MP4 yok).

## Çalıştırma (demo)

Proje kökünde (harfler/ klasörü web'in dışında olduğu için kökten sunulur):

```powershell
Set-Location "C:\Users\Aaa\Desktop\isaret dili"
python -m http.server 8000
```

Tarayıcı: `http://localhost:8000/web/demo.html`

## Notlar

- Ölçü sabit 300x276 (mevcut video alanıyla aynı). Butonlar 44px, `aria-pressed/label`, canlı durum (`aria-live`), `prefers-reduced-motion` = otomatik duraklatılmış başlar.
- React opsiyonel: `useEffect(() => { AvatarWidget.speak(text); }, [text])` ile bağlanır; ayrı paket gerekmez.
