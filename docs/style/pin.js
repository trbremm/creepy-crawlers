/* Keeps a page's animated or interactive part in view while the text and controls scroll (owner, 2026-12-08).
   Usage: <script src="../style/pin.js" data-pin="#stage, #other"></script> at the end of <body>.
   When the reader scrolls past a listed element, it moves to a smaller floating pane in the bottom-right corner
   (resized, not scaled, so pages that size their canvas from its box redraw it sharp), still running and clickable, and goes back into the page when its place scrolls into view again.
   If several are listed, only the one the reader passed last is pinned. The pane has a button to put it away. */
(function () {
  var script = document.currentScript;
  var css = document.createElement('style');
  css.textContent =
    '.cc-pinned{position:fixed!important;right:12px;bottom:12px;top:auto!important;left:auto!important;z-index:900;' +
    'margin:0!important;max-width:none!important;box-shadow:0 8px 28px rgba(0,0,0,.28);border-radius:10px;}' +
    '.cc-unpin{position:fixed;z-index:901;width:28px;height:28px;border-radius:50%;border:1px solid #ddd2bf;background:#fbf8f1;' +
    'color:#7a3b1e;font:600 16px/1 system-ui,sans-serif;cursor:pointer;display:none;padding:0}' +
    '.cc-unpin:hover{background:#7a3b1e;color:#fbf8f1}' +
    '@media (prefers-color-scheme:dark){.cc-unpin{background:#211c16;border-color:#3a3128;color:#d9925f}}';
  document.head.appendChild(css);

  var items = [];
  (script.dataset.pin || '').split(',').forEach(function (q) {
    q = q.trim(); if (!q) return;
    var el = document.querySelector(q); if (!el) return;
    var ph = document.createElement('div'); ph.setAttribute('aria-hidden', 'true'); ph.style.display = 'none';
    el.parentNode.insertBefore(ph, el);
    items.push({ el: el, ph: ph, on: false, off: false, style: '' });
  });
  if (!items.length) return;

  var btn = document.createElement('button');
  btn.className = 'cc-unpin'; btn.type = 'button'; btn.textContent = '×';
  btn.title = 'Put the floating view away'; btn.setAttribute('aria-label', btn.title);
  document.body.appendChild(btn);
  btn.addEventListener('click', function () { items.forEach(function (it) { if (it.on) { it.off = true; unpin(it); } }); btn.style.display = 'none'; });

  function pin(it) {
    var el = it.el, w = el.offsetWidth, h = el.offsetHeight;
    it.style = el.getAttribute('style') || '';
    it.ph.style.cssText = 'display:block;width:' + w + 'px;max-width:100%;height:' + h + 'px';
    var small = innerWidth < 700;
    var k = Math.min(1, (small ? innerWidth * 0.62 : Math.min(460, innerWidth * 0.42)) / w, innerHeight * (small ? 0.34 : 0.45) / h);
    el.style.width = Math.round(w * k) + 'px'; el.style.height = Math.round(h * k) + 'px'; el.style.minHeight = '0';
    el.classList.add('cc-pinned'); it.on = true;
    btn.style.right = (12 + w * k - 14) + 'px'; btn.style.bottom = (12 + h * k - 14) + 'px'; btn.style.display = 'block';
  }
  function unpin(it) {
    it.el.classList.remove('cc-pinned');
    if (it.style) it.el.setAttribute('style', it.style); else it.el.removeAttribute('style');
    it.ph.style.cssText = 'display:none'; it.on = false;
  }
  function update() {
    var want = null;
    items.forEach(function (it) {
      var r = (it.on ? it.ph : it.el).getBoundingClientRect();
      if (r.bottom > innerHeight * 0.25) it.off = false;          // back in view: allow pinning again later
      if (r.height && r.bottom < Math.min(r.height * 0.4, innerHeight * 0.25)) { if (!it.off) want = it; }  // scrolled well past it
      else if (want && r.top < innerHeight && r.bottom > 0) want = null;  // a later one is on screen: no floating view needed
    });
    items.forEach(function (it) { if (it.on && it !== want) unpin(it); });
    if (want && !want.on) pin(want);
    if (!items.some(function (it) { return it.on; })) btn.style.display = 'none';
  }
  var queued = false;
  function onScroll() { if (!queued) { queued = true; requestAnimationFrame(function () { queued = false; update(); }); } }
  addEventListener('scroll', onScroll, { passive: true });
  var lastW = innerWidth, lastH = innerHeight;
  addEventListener('resize', function () { if (innerWidth === lastW && innerHeight === lastH) return; lastW = innerWidth; lastH = innerHeight; items.forEach(function (it) { if (it.on) unpin(it); }); onScroll(); });
  update();
})();
