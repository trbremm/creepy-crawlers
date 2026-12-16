// Display only. The browser sends a recipe key and sensory cuts, never a motor vector.
window.boltDeck=(()=>{
  const $=id=>document.getElementById(id);
  const panel=$('pilot'),main=document.querySelector('main'),map=$('trail');
  const ctx=map.getContext('2d'),P=Pyro.kit(ctx);
  const paths={
    spark:'M3 25L19 5L18 20L33 8L29 25L45 14',
    rings:'M18 5a11 11 0 1 0 0 22a11 11 0 0 0 0-22 M30 5a11 11 0 1 0 0 22a11 11 0 0 0 0-22',
    effort:'M2 16h8l5-12 6 24 6-21 6 16 4-7h9',
    soft:'M3 16Q12 -7 24 16T45 16 M3 16Q12 39 24 16T45 16 M5 16h38',
    strong:'M2 16Q7 0 13 16T24 16T35 16T46 16 M2 16Q12 40 24 16T46 16 M2 16Q12 -8 24 16T46 16',
    aster:'M2 16H46 M24 1V31 M10 3L38 29 M10 29L38 3 M24 7a9 9 0 1 1 0 18a9 9 0 1 1 0-18',
    pair:'M21 5C12 -1 4 11 5 19S20 34 21 24Z M27 5C36 -1 44 11 43 19S28 34 27 24Z M10 13q9 0 5 9 M38 13q-9 0-5 9 M21 16h6'
  };
  const hints={spark:'Yin · Familiar directions lose their pull faster',rings:'Two memory rings',effort:'Effort reshapes the seams',soft:'Gentle delayed feedback',
    aster:'Experimental · predicted and felt motion',strong:'Strong delayed feedback',pair:'Twin lobes · planar inputs only'};
  const glyphs={north:['↗','North'],orientation:['◩','Tilt'],gyro:['⟳','Gyro'],odometry:['⌁','Speed'],
    accel:['↟','Accel'],light:['☼','Light'],impact:['✳','Impact'],ir:['◌','IR'],power:['ϟ','Power'],
    feedback:['⇆','Roll'],display:['▦','LED'],rings:['◎','Memory']};
  let key='spark',state,record,example=false,clock,first=true,shown=false;
  const tabs=[$('preview'),$('watch')];
  function view(on){
    shown=on;panel.hidden=!on;main.hidden=on;
    $('physical').setAttribute('aria-pressed',String(on));
    if(on){
      for(const b of tabs)b.setAttribute('aria-pressed','false');
      if($('pause').textContent==='Pause')$('pause').click();
    }else pause();
  }
  $('physical').onclick=()=>view(true);
  for(const b of tabs)b.addEventListener('click',()=>{
    view(false);
    for(const t of tabs)t.setAttribute('aria-pressed',String(b===t));
  });
  function catalogue(s){
    for(const [id,label] of Object.entries(s.brains)){
      const button=document.createElement('button');
      button.id='brain-'+id;button.title=hints[id];
      button.innerHTML='<svg class="pyro" aria-hidden="true" viewBox="0 0 48 32"><path d="'+paths[id]+'"/></svg>';
      button.append(document.createTextNode(label));
      button.onclick=()=>{key=id;try{localStorage.setItem('t1Brain',key);}catch{}refresh();};
      $('brains').append(button);
    }
  }
  function channel(b,id,label){
    const [glyph,name]=glyphs[id];
    b.title=label;b.innerHTML='<i aria-hidden="true">'+glyph+'</i><em><u></u></em><span>'+name+'</span><output>—</output>';
  }
  function refresh(){
    if(!state)return;
    for(const id of Object.keys(state.brains)){
      const b=$('brain-'+id);b.disabled=state.active;
      b.setAttribute('aria-pressed',String(id===key));
    }
    $('caption').textContent=hints[key]+'  ·  '+(key==='rings'?'Original memory':'Separate memory');
    let count=0,total=0;
    for(const id of Object.keys(state.labels)){
      const b=$('sense-'+id),blocked=key==='pair'&&!state.planar.includes(id);
      b.classList.toggle('unmapped',blocked);b.disabled=blocked;
      const on=!blocked&&!state.off.includes(id);
      b.setAttribute('aria-pressed',String(on));
      if(!blocked)total++;
      if(on)count++;
    }
    $('senseCount').textContent=count+' / '+total;
    paint();
  }
  function draw(points){
    const w=map.width,h=map.height;
    P.ground(w,h);
    const xs=points.map(a=>a[0]),ys=points.map(a=>a[1]);
    const l=Math.min(0,...xs),r=Math.max(0,...xs),t=Math.max(0,...ys),b=Math.min(0,...ys);
    const scale=Math.min(25,(w-128)/Math.max(1,r-l),(h-128)/Math.max(1,t-b));
    const xy=([x,y])=>[w/2+(x-(l+r)/2)*scale,h/2-(y-(b+t)/2)*scale];
    const cm=10**Math.ceil(Math.log10(60/scale)),unit=cm*scale;
    const origin=xy([0,0]);
    for(let x=origin[0]%unit;x<w;x+=unit)P.thread([x,0],[x,h],{a:.18});
    for(let y=origin[1]%unit;y<h;y+=unit)P.thread([0,y],[w,y],{a:.18});
    const trail=points.map(xy);
    if(trail.length>1){
      P.line(trail,{w:4,a:.84,seed:1});
      for(let i=0;i<trail.length;i+=8)P.knot(...trail[i],3);
    }
    P.circle(...origin,10);
    P.ball(...(trail.at(-1)||origin),19);
    P.label(cm+' cm / grid',22,h-20,{size:23});
  }
  function paint(){
    if(!shown||!state)return;
    const frame=example?record.frames[+$('traceTime').value]:state.scope;
    $('traceTitle').textContent=example?'Replay · Yin · Fatigue':state.active?'Live · Odometry ≈':frame.path.length?'Last · '+state.brains[state.brain]:'Odometry · Yin';
    $('travel').textContent=(example?frame.cm:state.cm)+' cm';
    $('elapsed').textContent=frame.seconds.toFixed(1)+' s';
    $('playTrace').hidden=$('traceTime').hidden=!example;
    $('example').textContent=example?'↩ Yin':'↺ Sample';
    $('replayBar').hidden=state.active||!record;
    draw(example?record.path.slice(0,frame.points):frame.path);
    for(const id of Object.keys(state.labels)){
      const b=$('sense-'+id),v=frame.levels[id];
      b.style.setProperty('--level',Math.round((v||0)*100)+'%');
      b.querySelector('output').textContent=frame.readings[id]??'—';
    }
  }
  function pause(){clearInterval(clock);clock=null;$('playTrace').textContent='▶';}
  $('traceTime').oninput=()=>{pause();paint();};
  $('playTrace').onclick=()=>{
    if(clock)return pause();
    const slider=$('traceTime');
    if(+slider.value>=+slider.max)slider.value=0;
    $('playTrace').textContent='Ⅱ';
    clock=setInterval(()=>{
      slider.value=+slider.value+1;paint();
      if(+slider.value>=+slider.max)pause();
    },108);
  };
  $('example').onclick=()=>{pause();example=!example;paint();};
  function update(s){
    state=s;
    if(first){
      first=false;catalogue(s);
      if(!s.brains.spark)key='rings';
      try{const id=localStorage.getItem('t1Brain');if(Object.hasOwn(s.brains,id))key=id;}catch{}
      $('physical').hidden=false;
      view(!location.hash||location.hash==='#t1');
      fetch('/t1/example').then(r=>r.ok?r.json():null).then(data=>{
        if(!data)return;
        record=data;$('traceTime').max=String(data.frames.length-1);
        $('traceTime').value=$('traceTime').max;
        example=!state.active&&!state.scope.path.length;paint();
      }).catch(()=>{});
    }
    if(s.active){
      example=false;pause();key=s.brain;
      if(!shown)view(true);
    }
    for(const tab of tabs)tab.disabled=s.active;
    refresh();
  }
  $('physical').addEventListener('click',paint);
  return {update,channel,selected:()=>key};
})();
