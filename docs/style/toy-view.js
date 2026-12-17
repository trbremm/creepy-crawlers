// Pandora selects a view supplier during the site build. Only drawing code
// lives here. No clock, controller, simulation callbacks or saved preference.
(function (root) {
  'use strict';
  const kits = new WeakMap();
  const view = { active: false, mode: 'wood', paint, mount, draws: 0 };
  root.DaVinciView = view;

  function paint(base, name, args) {
    let pair = kits.get(base);
    if (!pair) {
      pair = { pen: DaVinci.pen(base), facets: DaVinci.facets(base) };
      kits.set(base, pair);
    }
    const kit = pair[view.mode];
    const [points, opts] = args;
    // Curves here include charts and filled polygons, not just tail fans.
    // Keep signal colours, opacity, closed paths and degenerate segments.
    if (name === 'ground') {
      const [width,height,,x=0,y=0] = args;
      const g = base.ctx;
      g.save();
      g.translate(x,y);
      if (view.mode === 'pen') {
        base.ground(...args.slice(0,3));
        g.fillStyle = '#fae8c591';
        g.fillRect(0,0,width,height);
      } else {
        g.fillStyle = '#d5e7ee';
        g.fillRect(0,0,width,height);
        g.fillStyle = '#bcd5e4';
        g.beginPath();
        g.moveTo(0,height);
        g.lineTo(width*0.28,height*0.82);
        g.lineTo(width*0.51,height);
        g.lineTo(width,height*0.73);
        g.lineTo(width,height);
        g.fill();
      }
      g.restore();
    } else if (name === 'curve' || name === 'line') {
      if (!points || points.length < 2) return;
      const g = base.ctx, o = opts || {};
      g.save();
      g.beginPath();
      points.forEach(([x,y],i) => i ? g.lineTo(x,y) : g.moveTo(x,y));
      if (o.close) g.closePath();
      if (o.fill) { g.fillStyle = o.fill; g.fill(); }
      g.strokeStyle = o.col || (view.mode === 'pen' ? '#52280e' : '#203054');
      g.globalAlpha *= o.a ?? 0.9;
      g.lineWidth = o.w ?? 1.4;
      g.lineJoin = view.mode === 'pen' ? 'round' : 'bevel';
      g.stroke();
      g.restore();
    } else {
      if ((name === 'leg' || name === 'tube') && (!points || points.length < 2)) return;
      const g = base.ctx;
      g.save();
      try {
        kit[name](...args);
        // Keep the original data wash over a body used as an indicator.
        if (name === 'ball' && (args[3]?.wash || args[3]?.fill)) {
          const [x,y,r,o] = args;
          g.beginPath();
          g.ellipse(x,y,r,o.ry ?? r,o.rot ?? 0,0,Math.PI*2);
          if (!o.wash) g.globalAlpha *= 0.55;
          g.fillStyle = o.wash || o.fill;
          g.fill();
        }
      } finally { g.restore(); }
    }
    view.draws++;
  }

  function script(src) {
    return new Promise((resolve,reject) => {
      const tag = document.createElement('script');
      tag.src = src;
      tag.onload = resolve;
      tag.onerror = () => reject(new Error('Cannot load ' + src));
      document.head.appendChild(tag);
    });
  }

  async function mount(route, base, engine) {
    view.route = route;
    if (route.via === 'plan') return;
    const nav = document.querySelector('.cc-bar') || document.querySelector('h1');
    if (!nav) return;
    const host = document.createElement('span');
    host.className = 'cc-davinci';
    const panel = host.attachShadow({mode:'open'});
    panel.innerHTML = '<style>label{font:500 14px system-ui;display:inline-flex;align-items:center;gap:7px}'+
      'select{font:inherit;color:inherit;background:transparent;padding:5px 7px;border:1px solid currentColor;border-radius:6px}'+
      'option{color:#291809;background:#fff2db}</style>'+
      '<label>DaVinci <select aria-label="Drawing style">'+
      '<option value="wood">Original</option><option value="pen">Leonardo</option>'+
      '<option value="facets">Faceted</option></select></label>';
    const control = panel.querySelector('select');
    if (route.via !== 'canvas') control.options[0].text = 'Pyrography';
    host.title = route.via !== 'canvas' ? 'Restyle the next drawing. The simulation keeps running.' :
      'Restyle round shapes on the next drawing. Existing data colours stay in place.';
    let restore = [], loaded = false;
    control.onchange = async () => {
      control.disabled = true;
      try {
        if (!loaded) {
          for (const asset of engine) await script(base + asset);
          loaded = true;
        }
        restore.forEach(undo => undo());
        restore = [];
        view.mode = control.value;
        view.draws = 0;
        view.active = view.mode !== 'wood' && route.via !== 'canvas';
        if (view.mode !== 'wood' && route.via === 'canvas') {
          for (const canvas of document.querySelectorAll('canvas')) {
            const ctx = canvas.getContext('2d');
            if (ctx) restore.push(DaVinci.discs(ctx, view));
          }
        }
        view.redrawing = true;
        try { window.dispatchEvent(new Event('davinci-redraw')); }
        finally { view.redrawing = false; }
      } catch (error) {
        control.value = 'wood';
        view.active = false;
        host.title = error.message;
        console.warn(error);
      } finally { control.disabled = false; }
    };
    nav.appendChild(host);
  }
})(window);
