'use strict';
const $=id=>document.getElementById(id),V=Vibration;
const ctx=document.querySelector('canvas').getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx);
const label=(s,x,y,size=23)=>P.label(s,x,y,{size,bold:true});
let saved=[],timer,begin,buffer=[],extra=false;
function board(title){
  P.ground(720,460,12);
  label(title,24,34,26);
}
let repaintMotion;
globalThis.addEventListener?.('davinci-redraw', () => repaintMotion?.());
function report(rows,title){
  if(rows.length<2||rows.some((r,i)=>!Object.values(r).every(Number.isFinite)||(i&&r.t<=rows[i-1].t)))
    throw Error('Use increasing sample times with three numeric axes.');
  const series=rows.map(r=>({...r,t:r.t-rows[0].t})).filter(r=>r.t<10);
  if(series.at(-1).t<9.8||series.some((r,i)=>i&&r.t-series[i-1].t>.25))
    throw Error('Need ten seconds of continuous motion samples. Try again.');
  const x=V.centre(series),w=V.fit([x.slice(0,series.findIndex(r=>r.t>=5))]);
  const test=[];
  let raw=0,error=0,still=0,n=0;
  series.forEach(({t},i)=>{
    if(t<1){still+=V.energy(x[i]);n++;}
    if(t<6)return;
    const p=V.predict(x,i,w),e=V.sub(x[i],p);
    raw+=V.energy(x[i]);error+=V.energy(e);
    test.push([t,...[x[i],p,e].map(v=>Math.sqrt(V.energy(v)))]);
  });
  const change=100*(1-error/raw);
  $('result').textContent=raw<=Math.max(1e-12,1.2*still*test.length/n)?'Little motion above baseline':
    Math.abs(change).toFixed(1)+'% '+(change>=0?'less':'more')+' squared error';
  $('info').textContent=title+' · '+(series.length/10).toFixed(1)+' samples/s. Test RMS motion '+
    Math.sqrt(raw/test.length).toFixed(4)+' m/s². Residual '+Math.sqrt(error/test.length).toFixed(4)+' m/s².';
  repaintMotion = () => {
    board(title+'   /   test only');
    const scale=76/Math.max(.00001,...test.map(r=>Math.max(...r.slice(1))));
    ['Measured','Predicted','Remaining'].forEach((name,j)=>{
      const y=151+j*124;
      label(name,24,y-49,22);
      P.seg(163,y,690,y,{a:.6});
      let last=null;
      for(const r of test){
        const a=163+131*(r[0]-6),b=y-scale*r[j+1];
        if(last)P.seg(...last,a,b,{w:1.6});
        last=[a,b];
      }
    });
    for(let i=0;i<5;i++)label((i+6)+' s',153+i*131,432,18);
  };
  repaintMotion();
  saved=series;
  $('save').disabled=$('clear').disabled=false;
  $('cue').textContent='Ready';
}
function simulate(){
  const hz=+$('freq').value;
  $('hz').textContent=hz+' Hz';
  const taps=[1.4,2.4,3.4,4.4,6.4,7.4,8.4,9.4];
  if(extra)taps.push(7.68);
  const rows=Array.from({length:600},(_,i)=>{
    const t=i/60;
    let v=0;
    for(const a of taps)if(t>=a)v+=Math.exp(-5*(t-a))*Math.cos(2*Math.PI*(a<5?8:hz)*(t-a));
    return {t,x:.25*v,y:.01*Math.sin(i*1.52),z:9.81+v};
  });
  report(rows,'Simulated table');
}
$('extra').onclick=()=>{extra=!extra;$('extra').setAttribute('aria-pressed',String(extra));simulate();};
$('freq').oninput=$('sim').onclick=simulate;
simulate();
