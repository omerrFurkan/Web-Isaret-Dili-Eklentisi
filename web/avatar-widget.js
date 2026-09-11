import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// ENGELSİZ ÇEVİRİ yüzen panel: sahne + köşe hapları + lacivert kontrol barı + alt bilgi.
// GLB klipleri (03_make_actions.py): TID_Merhaba, TID_Tesekkurler, TID_KabulEt, TID_Idle
// ponytail: tek mixer + kuyruk bitince Idle; per-klip state yok
const GLB_URL = '../export/avatar_tid.glb';
const SPEEDS = [1.0, 1.2, 1.5, 2.0];
const TEXT_TO_CLIP = {
  merhaba: 'TID_Merhaba',
  'teşekkürler': 'TID_Tesekkurler', tesekkurler: 'TID_Tesekkurler', 'tesekkur': 'TID_Tesekkurler',
  kabul: 'TID_KabulEt', 'kabulet': 'TID_KabulEt',
};
const IDLE_CLIP = 'TID_Idle';
// Boşta dönecek varsayılan video (harfler içinden verilecek dosya adı buraya yazılacak)
const DEFAULT_VIDEO = '../harfler/default/default-1.mp4';

const norm = (t) => (t || '').toLocaleLowerCase('tr-TR').trim();

export function initAvatarWidget(opts = {}) {
  const mount =
    opts.mount ||
    document.querySelector('#engelsizPanel .engelsiz-panel .videos-container') ||
    document.querySelector('#engelsizPanel .videos-container');
  if (!mount) return null;
  if (mount.dataset.avatar3d === '1') return window.AvatarWidget || null;
  mount.dataset.avatar3d = '1';

  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // --- Panel DOM ---
  const panel = document.createElement('div');
  panel.className = 'avatar3d-panel';
  panel.setAttribute('role', 'region');
  panel.setAttribute('aria-label', 'İşaret dili çeviri paneli');

  // Sahne + köşe hapları
  const stage = document.createElement('div');
  stage.className = 'videos-container avatar3d-stage';
  stage.setAttribute('data-drag', '');
  const canvas = document.createElement('canvas');
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', 'İşaret dili çeviri animasyonu');
  stage.appendChild(canvas);

  // Harf videosu: sahnede sabit duran tek <video> (yedek elemanla aynı ölçüde).
  // Kuyruk varken harfleri sırayla oynatır, boşta varsayılan videoyu döngüler.
  const letterVideo = document.createElement('video');
  letterVideo.setAttribute('playsinline', '');
  letterVideo.setAttribute('preload', 'auto');
  letterVideo.setAttribute('aria-label', 'Harf harf işaret dili videosu');
  letterVideo.className = 'avatar3d-letter';
  letterVideo.style.display = 'none';
  stage.appendChild(letterVideo);

  const likePill = document.createElement('div');
  likePill.className = 'avatar3d-corner avatar3d-corner--left';
  const btnLike = document.createElement('button');
  btnLike.setAttribute('aria-label', 'Çeviriyi beğen');
  btnLike.setAttribute('aria-pressed', 'false');
  btnLike.textContent = '👍';
  const btnDislike = document.createElement('button');
  btnDislike.setAttribute('aria-label', 'Çeviriyi beğenme');
  btnDislike.setAttribute('aria-pressed', 'false');
  btnDislike.textContent = '👎';
  likePill.append(btnLike, btnDislike);
  stage.appendChild(likePill);

  const btnClose = document.createElement('button');
  btnClose.className = 'avatar3d-corner avatar3d-corner--right';
  btnClose.setAttribute('aria-label', 'Kapatmak için tıklayın');
  btnClose.textContent = '✕';
  stage.appendChild(btnClose);
  panel.appendChild(stage);

  // Lacivert kontrol barı
  const controls = document.createElement('div');
  controls.className = 'control-area avatar3d-bar';
  const brand = document.createElement('a');
  brand.className = 'avatar3d-brand';
  brand.href = 'https://demo.yuksekihtisas.edu.tr/';
  brand.target = '_blank';
  brand.setAttribute('aria-label', 'Demo Yüksek İhtisas web sitesini yeni sekmede aç');
  brand.textContent = '🤟';
  const btnPlay = document.createElement('button');
  btnPlay.className = 'avatar3d-play';
  btnPlay.setAttribute('aria-label', 'Çeviriyi oynat');
  btnPlay.setAttribute('aria-pressed', String(!reduced));
  btnPlay.textContent = '▶';
  const btnRestart = document.createElement('button');
  btnRestart.className = 'avatar3d-iconbtn';
  btnRestart.setAttribute('aria-label', 'Çeviriyi baştan oynat');
  btnRestart.textContent = '⟲';
  controls.append(brand, btnPlay, btnRestart);
  const speedBtns = SPEEDS.map((s) => {
    const b = document.createElement('button');
    b.className = 'avatar3d-speed' + (s === 1.0 ? ' active' : '');
    b.textContent = 'x' + s.toFixed(1);
    b.setAttribute('aria-label', 'Çeviri hızını ' + s.toFixed(1) + 'x yap');
    b.setAttribute('aria-pressed', s === 1.0 ? 'true' : 'false');
    controls.appendChild(b);
    return b;
  });
  const btnMsg = document.createElement('button');
  btnMsg.className = 'avatar3d-iconbtn';
  btnMsg.setAttribute('aria-label', 'Geri bildirim gönder');
  btnMsg.textContent = '✉';
  controls.appendChild(btnMsg);
  panel.appendChild(controls);

  // Alt bilgi kartı
  const caption = document.createElement('div');
  caption.className = 'avatar3d-caption';
  const title = document.createElement('p');
  title.className = 'avatar3d-caption-title';
  title.textContent = 'ENGELSİZ ÇEVİRİ';
  const hint = document.createElement('p');
  hint.className = 'avatar3d-caption-hint';
  hint.textContent = '"Çeviri ekranını sitede istediğiniz yere taşıyabilirsiniz."';
  const status = document.createElement('p');
  status.className = 'avatar3d-status';
  status.setAttribute('aria-live', 'polite');
  status.textContent = 'Hazır';
  caption.append(title, hint, status);
  panel.appendChild(caption);

  mount.prepend(panel);

  // Solda yüzen açma butonu — panel kapalı başlar
  const launcher = document.createElement('button');
  launcher.className = 'avatar3d-launcher';
  launcher.setAttribute('aria-label', 'İşaret dili çevirmenini aç');
  launcher.textContent = '🤟';
  document.body.appendChild(launcher);
  panel.hidden = true;

  const selectedText = () => (window.getSelection ? window.getSelection().toString().trim() : '');

  // --- Three.js sahne ---
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setSize(360, 330, false);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(30, 360 / 330, 0.1, 50);
  cam.position.set(0, 1.4, 2.6);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x444455, 1.1));
  const sun = new THREE.DirectionalLight(0xffffff, 1.2);
  sun.position.set(1, 3, 2);
  scene.add(sun);

  let mixer = null, clips = {}, current = null, queue = [];

  // --- Harf videosu kuyruğu (harfler/HARF/HARF-1.mp4) ---
  // ponytail: tek <video>, ended→sonraki; eksik dosya atlanır, kelime sonunda kısa duraklama
  const harfURL = (up) => {
    const rel = up === 'P' ? 'p/p-1.mp4' : up + '/' + up + '-1.mp4'; // p klasörü küçük harf
    return encodeURI('../harfler/' + rel);
  };
  let vQueue = [], vIx = -1, videoMode = false, vPlayed = 0, lastSpoken = '';

  function showVideo() {
    canvas.style.display = 'none';
    letterVideo.style.display = 'block';
  }
  function showCanvas() {
    letterVideo.pause();
    letterVideo.style.display = 'none';
    canvas.style.display = 'block';
  }
  function playDefault() {
    // Varsayılan video tanımlıysa döngüyle oynat, yoksa 3D sahneye dön
    if (!DEFAULT_VIDEO) { videoMode = false; showCanvas(); return; }
    videoMode = true;
    showVideo();
    letterVideo.loop = true;
    letterVideo.playbackRate = SPEEDS[speedIx];
    if (letterVideo.dataset.key !== DEFAULT_VIDEO) {
      letterVideo.src = DEFAULT_VIDEO;
      letterVideo.dataset.key = DEFAULT_VIDEO;
    }
    letterVideo.play().catch(() => { letterVideo.muted = true; return letterVideo.play().catch(() => {}); });
  }
  function playLetter(i) {
    vIx = i;
    const item = vQueue[i];
    if (!item) { // kuyruk bitti: varsayılan videoya dön
      say(vPlayed === 0 ? 'Hiçbir harf videosu oynatılamadı — sunucuyu proje kökünden başlatın (web/ klasöründen değil)' : 'Hazır');
      playDefault();
      return;
    }
    videoMode = true;
    showVideo();
    letterVideo.loop = false;
    letterVideo.playbackRate = SPEEDS[speedIx];
    say('Harf ' + (i + 1) + '/' + vQueue.length + ': ' + item.ch);
    if (letterVideo.dataset.key !== item.url) {
      letterVideo.src = item.url;
      letterVideo.dataset.key = item.url;
    }
    // Otomatik oynatma engeline takılmamak için: önce sesli dene, olmazsa sessiz oynat
    letterVideo.play().catch(() => { letterVideo.muted = true; return letterVideo.play().catch(() => {}); });
    const nx = vQueue[i + 1]; // sonrakini önceden yükle
    if (nx && !nx.pre) { nx.pre = true; const p = document.createElement('video'); p.preload = 'auto'; p.src = nx.url; }
  }
  letterVideo.onended = () => {
    if (!videoMode || letterVideo.loop) return;
    const gap = vQueue[vIx] && vQueue[vIx].wordEnd ? 450 : 120;
    setTimeout(() => { if (videoMode && !letterVideo.loop) playLetter(vIx + 1); }, gap);
  };
  letterVideo.onerror = () => { if (videoMode && !letterVideo.loop) playLetter(vIx + 1); };
  letterVideo.onplaying = () => { vPlayed++; };
  let speedIx = 0, playing = !reduced, opened = false;

  // Boşta default video döner
  function idleWait() {
    showText('');
    playDefault();
  }
  const say = (t) => { status.textContent = t; };
  const showText = (t) => { hint.textContent = t ? '\u201C' + t + '\u201D' : '\u201CÇeviri ekranını sitede istediğiniz yere taşıyabilirsiniz.\u201D'; };

  function crossFadeTo(name, dur = 0.3) {
    const clip = clips[name];
    if (!mixer || !clip) return false;
    const next = mixer.clipAction(clip);
    next.reset().setLoop(name === IDLE_CLIP ? THREE.LoopRepeat : THREE.LoopOnce, Infinity);
    next.clampWhenFinished = name !== IDLE_CLIP;
    if (current && current !== next) current.crossFadeTo(next, dur, false);
    else next.fadeIn(dur).play();
    current = next;
    if (name !== IDLE_CLIP) {
      const onEnd = (e) => {
        if (e.action === next) { mixer.removeEventListener('finished', onEnd); nextClip(); }
      };
      mixer.addEventListener('finished', onEnd);
    }
    say('Oynatılıyor: ' + name);
    return true;
  }
  function nextClip() {
    const name = queue.shift();
    if (name && clips[name]) return crossFadeTo(name);
    if (DEFAULT_VIDEO) { playDefault(); return; } // boşta varsayılan video döner
    if (clips[IDLE_CLIP]) return crossFadeTo(IDLE_CLIP);
    say('Hazır');
  }

  new GLTFLoader().load(GLB_URL,
    (gltf) => {
      scene.add(gltf.scene);
      mixer = new THREE.AnimationMixer(gltf.scene);
      mixer.timeScale = SPEEDS[speedIx];
      for (const c of gltf.animations || []) clips[c.name] = c;
      if (!clips[IDLE_CLIP] && gltf.animations?.length) clips[IDLE_CLIP] = gltf.animations[0];
      if (reduced) { mixer.setTime(0); mixer.update(0); say('Duraklatıldı (hareket azaltma açık)'); }
      else say('Hazır');
    },
    undefined,
    () => {
      // GLB yoksa sessizce harf/varsayılan videolara geç
      nextClip();
    });

  const clock = new THREE.Clock();
  function tick() {
    if (!opened) return;
    requestAnimationFrame(tick);
    const dt = Math.min(clock.getDelta(), 0.05);
    if (mixer && playing) mixer.update(dt);
    renderer.render(scene, cam);
  }
  tick();

  // --- Kontroller ---
  function setPlaying(p) {
    playing = p;
    btnPlay.textContent = p ? '⏸' : '▶';
    btnPlay.setAttribute('aria-label', p ? 'Çeviriyi duraklat' : 'Çeviriyi oynat');
    btnPlay.setAttribute('aria-pressed', String(p));
    btnPlay.classList.toggle('is-paused', !p);
    if (videoMode) { if (p) letterVideo.play().catch(() => {}); else letterVideo.pause(); }
  }
  btnPlay.onclick = () => setPlaying(!playing);
  btnRestart.onclick = () => {
    queue = [];
    if (mixer) { mixer.stopAllAction(); current = null; }
    setPlaying(true);
    if (vQueue.length) playLetter(0); // en son okunan kuyruk
    else if (lastSpoken) api.speak(lastSpoken); // kuyruk yoksa son metni tekrar kur
    else {
      const t = selectedText();
      if (t.length > 1) api.speak(t);
      else idleWait();
    }
  };
  speedBtns.forEach((b, i) => { b.onclick = () => api.setSpeed(SPEEDS[i]); });
  const thumb = (btn, other) => {
    btn.onclick = () => {
      const v = btn.getAttribute('aria-pressed') !== 'true';
      btn.setAttribute('aria-pressed', String(v));
      other.setAttribute('aria-pressed', 'false');
    };
  };
  thumb(btnLike, btnDislike);
  thumb(btnDislike, btnLike);
  btnMsg.onclick = () => say('Geri bildirim için: bilgiislem@yuksekihtisas.edu.tr');
  btnClose.onclick = () => api.close();

  const api = {
    // Not: sürükleme avatar-drag.js'tedir (modülden bağımsız, Three.js'siz de çalışır)
    speak(text) {
      const clean = (text || '').trim();
      showText(clean);
      queue = []; // 3D kuyruğunu iptal et, harf videosuna geç
      vQueue = []; vPlayed = 0;
      for (const c of [...clean.toLocaleLowerCase('tr-TR')]) {
        if (c === ' ') { if (vQueue.length) vQueue[vQueue.length - 1].wordEnd = true; continue; }
        const up = c.toLocaleUpperCase('tr-TR');
        if (!/[A-ZÇĞİÖŞÜ]/u.test(up)) continue;
        vQueue.push({ ch: up, url: harfURL(up) });
      }
      if (!vQueue.length) { say('Bu metin için harf videosu bulunamadı'); return false; }
      lastSpoken = clean;
      setPlaying(true);
      playLetter(0);
      return true;
    },
    play: () => setPlaying(true),
    pause: () => setPlaying(false),
    restart: () => btnRestart.click(),
    setSpeed(s) {
      const i = SPEEDS.indexOf(s);
      if (i < 0) return;
      speedIx = i;
      if (mixer) mixer.timeScale = s;
      // Hem anlık hem de sonraki yüklemeler için uygula
      letterVideo.playbackRate = s;
      letterVideo.defaultPlaybackRate = s;
      speedBtns.forEach((b, j) => {
        b.setAttribute('aria-pressed', String(i === j));
        b.classList.toggle('active', i === j);
      });
      say('Hız: x' + s.toFixed(1));
    },
    close() { opened = false; setPlaying(false); panel.hidden = true; launcher.hidden = false; say('Kapatıldı'); },
    open() {
      opened = true; panel.hidden = false; launcher.hidden = true;
      setPlaying(true); tick();
      const t = selectedText();
      if (t.length > 1) api.speak(t);
      else idleWait();
    },
  };
  window.AvatarWidget = api;

  // Başlatıcı + panel açıkken seçim takibi (600ms debounce)
  // Seçim kalkarsa default videoya dön; panel içi tıklamalar seçimi bozmasın diye baskılanır
  launcher.onclick = () => api.open();
  let selTimer = null, suppressSel = false, suppressTimer = null;
  panel.addEventListener('pointerdown', () => {
    suppressSel = true;
    clearTimeout(suppressTimer);
    suppressTimer = setTimeout(() => { suppressSel = false; }, 800);
  }, true);
  document.addEventListener('selectionchange', () => {
    if (panel.hidden || suppressSel) return;
    clearTimeout(selTimer);
    selTimer = setTimeout(() => {
      const t = selectedText();
      if (t.length > 1) { api.speak(t); return; }
      // Seçim kalktı: kuyruk ortasındaysa durdurup default videoya dön
      if (videoMode && !letterVideo.loop) {
        queue = []; vQueue = [];
        say('Hazır');
        playDefault();
      }
    }, 600);
  });
  return api;
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => initAvatarWidget());
else initAvatarWidget();
