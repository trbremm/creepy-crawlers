/* site.js: the shared shell of every page (2026-12-13). Guide: docs/style/SITE.md.
   <link rel="stylesheet" href="../style/site.css"> <script src="../style/site.js" defer></script>
   It reads the registry (style/pages.js, built from pages.json by `python docs/tools/site.py build`) and
   - puts the top bar on the page: the mark (home), the level and parent of this page, Method and Journal;
   - appends "More creatures / parts / ..." at the bottom: the other pages on the same level;
   - defines the burner's wobble filter for svg.pyro and card drawings when pyro.js is not loaded.
   <body data-cc="float"> keeps a full-screen toy clear: only a small round mark, top left.
   <body data-cc="bare"> adds nothing but the filter (pages inside frames). Never throws: a toy must keep running. */
(function () {
  'use strict';
  var me = document.currentScript;
  var root = me ? new URL('..', new URL(me.getAttribute('src'), location.href)).href : '/';
  // the mark: a loop volume (a ring of points) with one seam, the project's first operation
  var MARK = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="10.5" fill="none" stroke="currentColor" ' +
    'stroke-width="2.8" stroke-linecap="round" stroke-dasharray="0.1 5.4978"/>' +
    '<path d="M6.2 22.2 2.6 25.6" stroke="#c0391b" stroke-width="3" stroke-linecap="round"/>' +
    '<circle cx="16" cy="16" r="2.6" fill="currentColor" opacity=".8"/></svg>';

  // the question a toy asks, shown in the bar (pages.json "question"): a small burnt hook
  var QMARK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5.2 5.6C5.4 3.6 7 2.6 8.6 2.8c1.8.2 2.8 1.7 2.4 3.2-.4 1.4-2.2 1.9-2.8 3.1-.2.5-.2 1-.2 1.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="8" cy="13.2" r="1.2" fill="currentColor"/></svg>';

  function ready(fn) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn); else fn(); }
  function el(tag, attrs, html) { var e = document.createElement(tag); for (var k in attrs || {}) e.setAttribute(k, attrs[k]); if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function wobble() {
    if (document.getElementById('pyro-wobble')) return;
    var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('width', '0'); s.setAttribute('height', '0'); s.setAttribute('aria-hidden', 'true');
    s.style.position = 'absolute';
    s.innerHTML = '<defs><filter id="pyro-wobble" x="-5%" y="-5%" width="110%" height="110%">' +
      '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="n"/>' +
      '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>';
    document.body.appendChild(s);
  }

  function here(reg) {
    var path = location.pathname.replace(/index\.html$/, '');
    var rootPath = new URL(root).pathname;
    var rel = path.indexOf(rootPath) === 0 ? path.slice(rootPath.length) : path;
    for (var i = 0; i < reg.pages.length; i++) {
      var p = reg.pages[i], pp = p.path.replace(/index\.html$/, '');
      if (pp === rel) return p;
    }
    return null;
  }
  function byPath(reg, path) { for (var i = 0; i < reg.pages.length; i++) if (reg.pages[i].path === path) return reg.pages[i]; return null; }
  function level(reg, id) { for (var i = 0; i < reg.levels.length; i++) if (reg.levels[i].id === id) return reg.levels[i]; return null; }

  function bar(reg, page) {
    var nav = el('nav', { 'class': 'cc-bar', 'aria-label': 'Site' });
    var crumb = '';
    if (page && reg) {
      var parent = page.parent ? byPath(reg, page.parent) : null;
      var lvId = page.level || (parent && parent.level);
      var lv = lvId && level(reg, lvId);
      if (lv) crumb += '<a class="cc-tag lv-' + lv.id + '" href="' + root + '#' + lv.id + '">' + esc(lv.title) + '</a>';
      if (parent) crumb += '<span class="sep">/</span><a href="' + root + parent.path + '">' + esc(parent.title) + '</a>';
      crumb += '<span class="sep">/</span><b>' + esc(page.title) + '</b>';
      var q = page.question;
      if (q) crumb += '<span class="cc-q" title="The question this page asks">' + QMARK + esc(q) + '</span>';
    }
    nav.innerHTML = '<a class="cc-mark" href="' + root + '" title="Home">' + MARK + 'Creepy crawlers</a>' +
      '<span class="cc-crumb">' + crumb + '</span>' +
      '<span class="cc-links"><a href="' + root + 'method/">Method</a><a href="' + root + 'journal/">Journal</a></span>';
    document.body.insertBefore(nav, document.body.firstChild);
  }

  function more(reg, page) {
    var lvId = page.level || (page.parent && (byPath(reg, page.parent) || {}).level);
    var lv = level(reg, lvId); if (!lv) return;
    var mine = page.parent || page.path;
    var list = reg.pages.filter(function (p) { return p.level === lv.id && p.rank !== 'sub' && p.path !== mine; });
    var kids = reg.pages.filter(function (p) { return p.parent === mine && p.path !== page.path; });
    if (page.parent) { var par = byPath(reg, page.parent); if (par) kids.unshift(par); }
    var cards = kids.concat(list).slice(0, 8);
    if (!cards.length) return;
    var box = el('aside', { 'class': 'cc-more lv-' + lv.id, 'aria-label': 'More pages' });
    box.innerHTML = '<h2>More ' + esc(lv.title.toLowerCase()) + '</h2><p>' + esc(lv.line) + '</p><div class="cc-cards small">' +
      cards.map(function (p) {
        return '<a class="cc-card" href="' + root + p.path + '"><b>' + esc(p.title) + '</b><span>' + esc(p.blurb || (p.parent ? 'More on ' + ((byPath(reg, p.parent) || {}).title || '') : '')) + '</span></a>';
      }).join('') + '</div>';
    document.body.appendChild(box);
  }

  /* Faint moiré behind the page (owner 12-13): two families of burnt rings, one drifting with the scroll,
     so their interference slides as you read. Fixed, behind everything, never catches a click. */
  function moire() {
    if (document.querySelector('.cc-moire')) return;
    var NS = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'cc-moire'); svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('viewBox', '0 0 1000 1000'); svg.setAttribute('preserveAspectRatio', 'xMidYMid slice');
    function family(cx, cy, gap, n) {
      var g = document.createElementNS(NS, 'g');
      var d = '';
      for (var r = gap; r < gap * n; r += gap) d += 'M' + (cx - r) + ' ' + cy + 'a' + r + ' ' + r + ' 0 1 0 ' + (2 * r) + ' 0a' + r + ' ' + r + ' 0 1 0 ' + (-2 * r) + ' 0';
      var path = document.createElementNS(NS, 'path'); path.setAttribute('d', d);
      g.appendChild(path); svg.appendChild(g); return g;
    }
    var a = family(760, 180, 13, 90), b = family(800, 230, 13.6, 90);
    document.body.insertBefore(svg, document.body.firstChild);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var queued = false;
    function move() {
      queued = false;
      var y = window.scrollY || 0;
      b.setAttribute('transform', 'translate(' + (-0.04 * y).toFixed(1) + ' ' + (-0.18 * y).toFixed(1) + ') rotate(' + (y * 0.004).toFixed(2) + ' 800 230)');
      a.setAttribute('transform', 'translate(0 ' + (-0.08 * y).toFixed(1) + ')');
    }
    window.addEventListener('scroll', function () { if (!queued) { queued = true; requestAnimationFrame(move); } }, { passive: true });
  }

  function shell(reg) {
    try {
      var mode = document.body.getAttribute('data-cc') || '';
      wobble();
      if (document.querySelector('.cc-bar')) return;
      var page = reg ? here(reg) : null;
      var route = page && reg.views && reg.views.routes[page.path];
      if (route) {
        var entry = el('script', {src: root + 'style/toy-view.js'});
        entry.onload = function () { window.DaVinciView.mount(route, root, reg.views.engine); };
        document.head.appendChild(entry);
      }
      if (mode === 'bare') return;
      if (page && page.level) document.body.classList.add('lv-' + page.level);
      if (mode === 'float') {
        if (document.querySelector('.cc-home')) return;   // the toy keeps its own way home
        var a = el('a', { 'class': 'cc-float', href: root, title: 'Creepy crawlers: home', 'aria-label': 'Home' }, MARK);
        a.style.color = '#3a2415'; document.body.appendChild(a); return;
      }
      bar(reg, page);
      if (document.body.getAttribute('data-cc-more') !== 'off') moire();
      if (page && page.rank !== 'skip' && document.body.getAttribute('data-cc-more') !== 'off') more(reg, page);
    } catch (e) { if (window.console) console.warn('site.js', e); }
  }

  ready(function () {
    if (window.CC_PAGES) return shell(window.CC_PAGES);
    var s = document.createElement('script');
    s.src = root + 'style/pages.js';
    s.onload = function () { shell(window.CC_PAGES); };
    s.onerror = function () { shell(null); };
    document.head.appendChild(s);
  });
})();
