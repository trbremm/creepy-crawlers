'use strict';
(() => {
  const $ = id=>document.getElementById(id);
  const canvas = $('board'), ctx = canvas.getContext('2d');
  ctx.scale(2,2);
  const P = Pyro.kit(ctx);
  const from = 85, end = 295;
  let rows, config, running, tick, stamp;
  const point = ([x,y])=>[310+scale*x,205-scale*y];
  let scale;
  function text(s,x,y,size=16) {
    ctx.fillStyle='#452812';
    ctx.font='600 '+size+'px Georgia';
    ctx.fillText(s,x,y);
  }
  function draw() {
    const r = rows[tick];
    P.ground(620,520);
    const [x,y] = point(r.pos);
    const a = config.angle;
    const [u,v] = [310+165*Math.cos(a),205-165*Math.sin(a)];
    for(const radius of [55,110,165]) P.circle(310,205,radius,{w:.8,a:.26});
    P.thread(310,20,310,394);
    P.thread(123,205,497,205);
    if(config.taps.length) {
      P.smudge(u,v,17,17,{tint:'clay'});
      P.knot(u,v,5);
      P.circle(u,v,11);
      for(const tap of config.taps) {
        const age = tick-tap;
        if (age>=0 && age<24) P.circle(u,v,13+age*4,{w:2,a:1-age/24});
      }
    }
    const trail = rows.slice(from,tick+1).map(row=>point(row.pos));
    if (trail.length>1) P.line(trail,{a:.8,w:2.5,ends:false});
    P.knot(310,205,3);
    if(r.target) {
      const [tx,ty] = point(r.target);
      P.thread(x,y,tx,ty);
      P.circle(tx,ty,6);
    }
    const radius = .0365*scale;
    P.smudge(x+4,y+5,radius*1.3,radius*.92,{tint:'clay'});
    P.ball(x,y,radius);
    P.circle(x,y,radius*.72,{a:.5});
    P.knot(x+.71*radius*Math.cos(r.th),y-.71*radius*Math.sin(r.th),4);
    text('BOLT',18,28,19);
    text('5 cm',20,369,15);
    P.seg(20,381,20+.05*scale,381);
    for(const [i,key] of ['hunger','fatigue','flee','rest'].entries()) {
      const top = 30+i*49;
      text(key,514,top);
      P.thread(515,top+12,595,top+12);
      if(r[key]>.01) P.seg(515,top+12,515+80*r[key],top+12,{w:4});
    }
    text('Knocks heard',18,62);
    text(String(rows.slice(0,tick+1).filter(t=>t.pulse).length),18,90,25);
    const X = t=>112+(t-from)*484/(end-from);
    for (const [i,label] of ['Left','Right'].entries()) {
      const cy=428+53*i;
      text(label+'  '+r.wheels[i],16,cy+6);
      P.thread(112,cy,596,cy);
      const pts=rows.slice(from,tick+1).map(t=>[X(t.tick),cy-t.wheels[i]*21/255]);
      if(pts.length>1) P.line(pts,{w:1.6,wob:.12,ends:false});
    }
    for(const t of config.taps) P.seg(X(t),401,X(t),507,{w:1,a:.45});
    P.seg(X(tick),401,X(tick),507,{w:1.8});
    $('time').value=tick;
    $('clock').textContent=((tick-105)/50).toFixed(2)+' s';
    $('play').textContent=running?'Pause':tick===end?'Replay':'Play';
    const d = Math.round(1000*r.projection);
    $('read').textContent=(config.taps.length ? Math.abs(d)+' mm '+(d<0?'away from':'toward')+' the knock' : 'No knock')+
      ' · '+(r.goal?'Following the open circle':'No active goal')+' · '+(r.recent?'Knock in short memory':'Listening');
  }
  function start() {
    const gap=+$('gap').value, count=+$('pattern').value;
    $('angleText').textContent=$('angle').value+'°';
    $('gapText').textContent=gap*20+' ms';
    $('gap').disabled=count!==2;
    config={angle:+$('angle').value*Math.PI/180,mode:$('mode').value,floor:$('floor').value,
      taps:[105,105+gap].slice(0,count),length:end+1,seed:1,world:11001};
    rows=EchoArena.arena(config);
    scale=Math.min(620,157/Math.max(...rows.map(r=>Math.max(Math.hypot(...r.pos),Math.hypot(...(r.target||[0]))))));
    tick=from;
    running=true;
    stamp=performance.now();
    draw();
  }
  function frame(now) {
    if (running && now-stamp>=20) {
      const n=Math.floor((now-stamp)/20);
      tick=Math.min(end,tick+n);
      stamp+=n*20;
      running=tick<end;
      draw();
    }
    requestAnimationFrame(frame);
  }
  canvas.onclick=e=>{
    const b=canvas.getBoundingClientRect();
    $('angle').value=Math.round(Math.atan2(205-(e.clientY-b.top)*520/b.height,
      (e.clientX-b.left)*620/b.width-310)*180/Math.PI);
    start();
  };
  for(const id of ['angle','mode','floor','pattern','gap']) $(id).onchange=start;
  $('time').oninput=()=>{running=false;tick=+$('time').value;draw();};
  $('play').onclick=()=>{
    if(tick===end) tick=from;
    running=!running;
    stamp=performance.now();
    draw();
  };
  $('again').onclick=start;
  $('save').onclick=()=>{
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([JSON.stringify({config,rows})],{type:'application/json'}));
    link.download='bolt-knocks.json';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  };
  start();
  requestAnimationFrame(frame);
})();
