'use strict';
const $=id=>document.getElementById(id),V=Vibration;
const ctx=document.querySelector('canvas').getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx);
const label=(s,x,y,size=23)=>P.label(s,x,y,{size,bold:true});
let saved=[],timer,begin,buffer=[],extra=0,scene=null,index=0;
function board(title){
  P.ground(720,460,12);
  label(title,24,34,26);
}
function report(rows,title){
  if(rows.length<2||rows.some((r,i)=>!Object.values(r).every(Number.isFinite)||(i&&r.t<=rows[i-1].t)))
    throw Error('Use increasing sample times with three numeric axes.');
  const series=rows.map(r=>({...r,t:r.t-rows[0].t})).filter(r=>r.t<10);
  if(series.at(-1).t<9.8||series.some((r,i)=>i&&r.t-series[i-1].t>.25))
    throw Error('Need ten seconds of continuous motion samples. Try again.');
  const x=V.centre(series),q=x.slice(0,series.findIndex(r=>r.t>=1));
  const run=LoopTrust.run(x,q);
  const old=title==='Simulated table'?LoopTrust.run(x,q,{freeze:4}):null;
  scene={x,run,old,title};
  saved=series;
  $('save').disabled=$('clear').disabled=false;
  $('cue').textContent=title;
  show(title==='Simulated table'?4:run.events.length-1);
}
function errorRatio(x,p,start,n){
  let a=0,b=0;
  for(let i=start+1;i<=start+n;i++){
    a+=V.energy(x[i]);b+=V.energy(V.sub(x[i],p[i]));
  }
  return b/(a+1e-12);
}
window.addEventListener('davinci-redraw', () => { if (scene) show(index); });
function show(k){
  const {x,run,old,title}=scene;
  index=k;
  const e=run.events[k];
  $('prev').disabled=k<=0;
  $('next').disabled=k>=run.events.length-1;
  if(!e){
    board('No complete knocks');
    $('result').textContent='Try a clearer tap';
    $('info').textContent='Keep the first second still and leave time after the last tap.';
    $('explain').textContent='';
    return;
  }
  const i=e.start,n=e.after.length;
  board('After knock '+(k+1)+' of '+run.events.length+'   /   '+saved[i].t.toFixed(2)+' s');
  if(!n)label('No delay earned a place yet',110,135,27);
  e.after.forEach((w,j)=>{
    const r=run.rings[j],cx=360+(j-(n-1)/2)*Math.min(190,680/n);
    const radius=Math.min(48,200/n);
    for(let b=0;b<32;b++){
      const point=h=>[cx+radius*Math.cos(h*Math.PI/16),118+radius*Math.sin(h*Math.PI/16)];
      P.seg(...point(b),...point(b+1),{w:1+w*4});
    }
    for(let b=0;b<r.d;b++){
      const a=2*Math.PI*b/r.d-Math.PI/2;
      P.ball(cx+radius*Math.cos(a),118+radius*Math.sin(a),7,{wash:Pyro.tint('ember',.15+.8*w)});
    }
    P.label(Math.round(100*w)+'%',cx,118,{align:'center',size:22,bold:true});
    P.label((r.sign<0?'−':'+')+r.d+' ticks',cx,193,{align:'center',size:20,bold:true});
  });
  const a=x.slice(i,i+36).map((v,j)=>[Math.sqrt(V.energy(v)),Math.sqrt(V.energy(V.sub(v,run.pred[i+j])))]);
  const scale=76/Math.max(.00001,...a.flat());
  ['Measured','Remaining'].forEach((name,j)=>{
    const y=315+110*j;
    label(name,18,y-38,22);
    P.seg(160,y,690,y,{a:.5});
    a.forEach((r,b)=>{
      const h=y-scale*r[j];
      if(b)P.seg(160+15*(b-1),y-scale*a[b-1][j],160+15*b,h,{w:2});
      P.knot(160+15*b,h,2);
    });
  });
  const pct=100*(1-errorRatio(x,run.pred,i,35));
  $('result').textContent=Math.abs(pct).toFixed(1)+'% '+(pct>=0?'less':'more')+' tail error';
  $('info').textContent=(e.grew?'Grew a '+Math.abs(e.grew)+'-tick '+(e.grew<0?'reversing':'straight')+' loop. ':'No new loop. ')+
    'One tick averages '+(10000/saved.length).toFixed(1)+' ms.';
  let note='Weights above are for the next sample. Only earlier loops predicted this knock.';
  if(old&&k>=4&&old.events.length>=6){
    const r=old.events.map(v=>errorRatio(x,old.pred,v.start,12));
    const limit=(r[1]+r[2]+r[3])/3+.012969478505581389;
    note=r[4]<=limit?'Knock 5 raised no alarm.':k===4?'Knock 5 surprised the old ear. Try the next knock.':
      r[5]>limit?'Both 5 and 6 surprised the old ear. A repeated double can do this too.':'Knock 6 cleared the alarm from knock 5.';
  }
  $('explain').textContent=note;
}
function simulate(){
  const hz=+$('freq').value;
  $('hz').textContent=hz+' Hz';
  let seed=341;
  function noise(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed/4294967296-.5)*.032;}
  const rows=Array.from({length:600},(_,i)=>{
    let v=0;
    for(const [j,start] of [78,138,198,258,378,438,498,558].entries()){
      const f=j===4||j===5?hz:8;
      const wave=t=>t<0?0:Math.exp(-t/10)*Math.cos(2*Math.PI*f*t/60);
      v+=wave(i-start);
      if(j>=4&&j<4+extra)v+=.75*wave(i-start-4);
    }
    return {t:i/60,x:.25*v+noise(),y:noise(),z:9.81+v+noise()};
  });
  report(rows,'Simulated table');
}
$('extra').onclick=()=>{
  extra=(extra+1)%3;
  $('extra').textContent=['Double taps off','Double tap 5','Double taps 5 + 6'][extra];
  $('extra').setAttribute('aria-pressed',String(!!extra));simulate();
};
$('prev').onclick=()=>show(index-1);
$('next').onclick=()=>show(index+1);
$('freq').oninput=$('sim').onclick=simulate;
simulate();
