// Standalone receiver. Reading a frame or redrawing a page never writes material.
(function(root){
  'use strict';
  const panel=document.querySelector('[data-receiver]');
  const ui=panel.attachShadow({mode:'open'});
  ui.innerHTML=`
    <style>
      :host{display:block;min-width:0;margin:6px 0 14px}
      section{font:14px/1.35 Georgia,serif;color:#482b19;background:#fff5df;
        border:1px solid #b59870;border-radius:10px;padding:9px 11px;text-align:left}
      button{color:inherit;font:inherit;cursor:pointer;background:#f6e5c4;
        border:1px solid #936942;padding:6px 10px;border-radius:18px}
      button:disabled{opacity:.55;cursor:default}
      button:enabled:hover,button:focus-visible{background:#61391e;color:#fff8e9}
      div{display:flex;flex-wrap:wrap;gap:6px;margin:7px 0}
      svg{display:block;width:100%;height:54px}
      output{display:block;font-variant-numeric:tabular-nums}
    </style>
    <section>
      <strong>Live receiver</strong> · <span></span>
      <div><button id="load">Load ×12</button><button id="rest">Wait ×40</button>
      <button id="test">Reverse pulse</button></div>
      <svg class="pyro" viewBox="0 0 300 54" preserveAspectRatio="none" role="img"
        aria-label="Signed bend by site. Rust rises above zero and blue falls below.">
        <path stroke="#b59870" d="M0 27H300"/><g></g>
      </svg>
      <output aria-live="polite"></output>
      <details><summary>Try a reversal</summary>Load the current sample twice, wait, then send one opposing pulse at quarter strength. The pulse uses the sign of the last load at each site. Try again after Clear dents. Only the receiver changes. Bars show signed bend in sample order. A new layout starts fresh.</details>
    </section>`;
  const get=id=>ui.getElementById(id), output=ui.querySelector('output');
  ui.querySelector('span').textContent=panel.dataset.receiver;
  let source, key, last, geometry, points, shape;
  get('load').disabled=true;
  function reset(){
    key={};
    ui.querySelector('g').replaceChildren();
    output.textContent=last?'Released · last sample available for reversal':'Choose a sample and load it.';
    get('rest').disabled=get('test').disabled=!last;
  }
  reset();
  document.querySelector('[data-material]').addEventListener('materialclear',reset);
  function run(values,n,label){
    let drive;
    for(let i=0;i<n;i++) drive=points
      ? HyperBench.sites(key,values,()=>points)
      : HyperBench.bank(key,values);
    const bends=Array.from(drive,d=>d/.05);
    const width=300/bends.length;
    ui.querySelector('g').innerHTML=bends.map((v,i)=>
      '<path stroke="'+(v<0?'#526d71':'#a45229')+'" stroke-width="'+Math.min(18,width*.83)+
      '" d="M'+((i+.5)*width)+' 27v'+(-26*v)+'"/>').join('');
    const peak=bends.reduce((a,b)=>Math.abs(a)>=Math.abs(b)?a:b);
    const reversed=bends.filter((v,i)=>last[i]*v<0).length;
    output.textContent=label+' · peak '+(100*peak).toFixed(1)+'%'+
      (label==='Pulse'?' · '+reversed+' of '+last.filter(Boolean).length+' loaded sites reversed':'');
  }
  get('load').onclick=()=>{
    const sample=Array.from(source(),Number);
    if(!sample.length||!sample.every(Number.isFinite))throw Error('Invalid receiver sample');
    const next=geometry?.();
    if(next && (next.length!==sample.length || next.some(p=>![p.x,p.y,p.z].every(Number.isFinite))))
      throw Error('Receiver geometry does not match the sample');
    const id=JSON.stringify(next);
    if(sample.length!==last?.length || shape!==id) key={};
    points=next;
    shape=id;
    last=sample.map(x=>Math.max(-1,Math.min(1,x)));
    get('test').disabled=get('rest').disabled=false;
    run(last,12,last.some(Boolean)?'Loaded '+last.length+' sites':'Silent sample · try another frame');
  };
  get('rest').onclick=()=>run(last.map(()=>0),40,'Quiet');
  get('test').onclick=()=>run(last.map(x=>-.25*Math.sign(x)),1,'Pulse');
  root.HyperReceiver={
    sample(fn,positions){source=fn;geometry=positions;get('load').disabled=!fn;},
    peak(values){return values.reduce((a,b)=>Math.abs(a)>=Math.abs(b)?a:b,0);},
    normalize(values){const m=Math.abs(this.peak(values))||1;return values.map(x=>x/m);}
  };
})(globalThis);
