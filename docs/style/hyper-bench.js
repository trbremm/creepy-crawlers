// A material belongs to the physical state, never to the shared checkpoint.
// Consumers add the returned drive before tanh. No readout feeds back into the toy.
(function (root) {
  'use strict';
  // Some pages also replay a frozen reference. Reload to start both modes from rest.
  const referencePage = typeof document !== 'undefined' && document.currentScript?.hasAttribute('data-reference');
  const enabled = !referencePage || new URLSearchParams(location.search).get('material') === '1';
  let states = new WeakMap(), total = 0, bend = 0, dent = 0;
  const cylinder = p => p.r.map((r,i) => ({
    x:r*Math.cos(p.th[i]), y:r*Math.sin(p.th[i]), z:p.z[i]
  }));
  function slices(slots) {
    return slots.flatMap((p,i) => p ? [new HyperSlice(cylinder(p),i*p.r.length)] : []);
  }
  function columns(d) {
    const out = [];
    for (let a=0, b; a<d.n; a=b) {
      b=a+1;
      while (b<d.n && d.col[b]===d.col[a]) b++;
      const points = Array.from({length:b-a}, (_,i) => ({x:d.x[a+i],y:d.y[a+i],z:d.s[a+i]}));
      out.push(new HyperSlice(points,a));
    }
    return out;
  }
  function eye(d) {
    const p = HyperPlaces.eyes.find(p => p.bias.every((v,i) => Math.abs(v-d.bias[i])<.00002));
    if (!p) throw Error('Unrecognised eye geometry');
    return slices(Array(d.n/p.r.length).fill(p));
  }
  function advance(key,h,make,data) {
    if (!enabled) return new Float64Array(h.length);
    let state = states.get(key);
    if (!state) {
      state = {layers:make(data), drive:new Float64Array(h.length)};
      states.set(key,state);
    }
    for (const layer of state.layers) {
      layer.advance(h,state.drive);
      for (let i=0; i<layer.n; i++) {
        bend += Math.abs(layer.bend[i]);
        dent += Math.abs(layer.rest[i]);
      }
      total += layer.n;
    }
    return state.drive;
  }
  function add(h,u,make,data,scale=1) {
    const d = advance(h,h,make,data);
    for (let i=0; i<h.length; i++) u[i] += scale*d[i];
  }
  function clear() {
    states = new WeakMap();
    total = bend = dent = 0;
  }
  // The radial shelf uses a designed ring per hidden bank. The mean hidden
  // response of the previous pass supplies load, never the decoded answer.
  function radial(model) {
    const n = model.bias.length;
    const points = Array.from({length:n}, (_,i) => ({
      x:.6*Math.cos(2*Math.PI*i/n), y:.6*Math.sin(2*Math.PI*i/n), z:.5
    }));
    return [new HyperSlice(points)];
  }
  root.HyperBench = {
    // At .05 the second invert clock stops cycling. Both sustain .005.
    clock:(h,u,slots) => add(h,u,slices,slots,.1),
    // Stable banks use their own coordinates. Growing organs use one point
    // per cell so that a birth or a death cannot reindex the survivors.
    sites:(key,h,geometry) => advance(key,h,()=>[new HyperSlice(geometry())]),
    bank:(key,h) => advance(key,h,radial,{bias:h}),
    point:(cell,x) => advance(cell,[x],radial,{bias:[x]})[0],
    strip:(h,u,slots) => add(h,u,slices,slots),
    volume:(key,h,slots) => advance(key,h,slices,slots),
    radial:(model,h) => advance(model,h,radial,model),
    eye:(h,u,d) => add(h,u,eye,d),
    ring:(ring,h,d) => advance(ring,h,columns,d),
    // Separate axial spring histories follow the bond indices. Molting only
    // appends bonds, so an added site cannot take over an older spring.
    springs(brain,limit) {
      const keys=brain.strain;
      let owners=states.get(keys);
      if(!owners) states.set(keys,owners=[]);
      for(let i=0;i<keys.length;i++){
        const d=this.point(owners[i]??={},Math.min(1,keys[i]/limit));
        keys[i]*=1-.1*d;
      }
    },
    forget:key => states.delete(key),
    clear
  };
  if (typeof document === 'undefined') return;

  function mount() {
    const host = document.querySelector('[data-material]');
    if (!host) return;
    if (referencePage) {
      const link = document.createElement('a');
      const url = new URL(location.href);
      if (enabled) url.searchParams.delete('material');
      else url.searchParams.set('material','1');
      link.href = url.href;
      link.textContent = enabled ? 'Replay the original' : 'Try deformable material';
      host.before(link);
      if (!enabled) { host.hidden = true; return; }
    }
    const label = host.dataset.material;
    const tip = host.textContent;
    // Keep host page button selectors and canvas sizing out of the instrument.
    const ui = host.attachShadow({mode:'open'});
    ui.innerHTML = `
      <style>
        :host{display:block;min-width:0;margin:6px 0;text-align:left}
        section{font:14px/1.35 Georgia,serif;color:#482b19;background:#f5e6c9;border:1px solid #b59870;border-radius:10px;padding:8px 11px}
        header{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
        strong{flex:1;font-size:16px;min-width:100px}
        button{font:inherit;background:#fff8e9;border:1px solid #805236;border-radius:16px;padding:6px 11px;color:inherit;cursor:pointer}
        button:hover,button:focus-visible{background:#61391e;color:#fff8e9}
        .meter{display:grid;grid-template-columns:37px 1fr 42px;gap:7px;align-items:center}
        output{font-variant-numeric:tabular-nums;text-align:right}
        i{height:6px;border-radius:5px;background:#d6c3a1;overflow:hidden}
        b{display:block;height:100%;width:0;background:#526d71}
        #rest{background:#a45229}
        details{margin-top:4px;font-size:13px}summary{cursor:pointer}
      </style>
      <section>
        <header><strong></strong><button type="button">Clear dents</button></header>
        <div class="meter">Bend<i><b id="bend"></b></i><output>–</output></div>
        <div class="meter">Dent<i><b id="rest"></b></i><output>–</output></div>
        <details><summary></summary>Activity bends each point. A strong bend shifts its resting shape and changes the next signal. Bars show mean magnitudes across active points since the last sample, relative to their limits. Clearing releases both and empties delayed signals. Recorded results use the original parts.</details>
      </section>`;
    ui.querySelector('strong').textContent = label;
    ui.querySelector('summary').textContent = tip;
    const bars = ui.querySelectorAll('b'), values = ui.querySelectorAll('output');
    const button = ui.querySelector('button');
    function show(i,x) {
      bars[i].style.width = 100*x+'%';
      values[i].textContent = (100*x).toFixed(1)+'%';
    }
    let timer;
    button.onclick = () => {
      clear(); host.dispatchEvent(new Event("materialclear")); show(0,0); show(1,0);
      button.textContent = 'Cleared';
      clearTimeout(timer);
      timer = setTimeout(()=>button.textContent='Clear dents',800);
    };
    setInterval(() => {
      if (!total) return;
      show(0,bend/total); show(1,dent/(.35*total));
      total = bend = dent = 0;
    },150);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',mount);
  else mount();
})(globalThis);
