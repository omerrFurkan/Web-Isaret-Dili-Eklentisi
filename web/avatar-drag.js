/* Bağımsız sürükleme: modül değil, Three.js/GLB gerekmez, file:// ile bile çalışır.
   Tutamaç: .avatar3d-head, .child-item.close veya [data-drag] — yoksa panelin üst 40px'i. */
(function () {
  function init() {
    var root = document.getElementById('engelsizPanel');
    if (!root || root.dataset.dragReady === '1') return;
    root.dataset.dragReady = '1';
    var sx = 0, sy = 0, ox = 0, oy = 0, dragging = false, handle = null;

    function findHandle() {
      return root.querySelector('.avatar3d-head, .child-item.close, [data-drag]') || root;
    }
    function onDown(e) {
      if (e.button !== undefined && e.button !== 0) return;
      handle = findHandle();
      if (!handle || (handle.contains && !handle.contains(e.target))) return; // panel dışı dokunuş: taşıma yok
      var t = e.target;
      var onMedia = t.closest && t.closest('canvas, video');
      // Düğme/girdi/bağlantı üzerinden tutma yok (sahne medyası hariç: data-drag tutamaçtır)
      if (!onMedia && t.closest && t.closest('button, input, textarea, a')) return;
      // Tutamaç yoksa sadece üst şeritten tutmaya izin ver
      if (handle === root) {
        var r0 = root.getBoundingClientRect();
        if (e.clientY - r0.top > 40) return;
      }
      dragging = true;
      var r = root.getBoundingClientRect();
      var cs = getComputedStyle(root);
      if (cs.position !== 'fixed' && cs.position !== 'absolute') root.style.position = 'fixed';
      root.style.left = r.left + 'px';
      root.style.top = r.top + 'px';
      root.style.right = 'auto';
      root.style.bottom = 'auto';
      root.style.margin = '0';
      sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
      document.body.style.userSelect = 'none';
      e.preventDefault();
    }
    function onMove(e) {
      if (!dragging) return;
      var nx = Math.min(Math.max(0, ox + e.clientX - sx), window.innerWidth - root.offsetWidth);
      var ny = Math.min(Math.max(0, oy + e.clientY - sy), window.innerHeight - root.offsetHeight);
      root.style.left = nx + 'px';
      root.style.top = ny + 'px';
    }
    function onUp() {
      dragging = false;
      document.body.style.userSelect = '';
    }
    document.addEventListener('pointerdown', onDown, true);
    document.addEventListener('pointermove', onMove, true);
    document.addEventListener('pointerup', onUp, true);
    document.addEventListener('pointercancel', onUp, true);
    // Dokunmatik kaydırma tutamacı engellemesin
    var h = findHandle();
    if (h) { h.style.touchAction = 'none'; h.style.cursor = 'move'; }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
