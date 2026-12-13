/* node volumes/seam_listen.cjs */
const {solo,X,Y,box,taps}=require('./seam_dialogue.cjs');
const {size,N,mask,advance}=require('./seam_particle.cjs');
const {at}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');
const d=4,src=i=>at(i%N-d,(i/N|0)+d);
const A=box(X), B=box(X+d).map(i=>i-d*N),tips=taps(X+d).map(i=>i-d*N);
const outside=Array.from({length:size},(_,i)=>i).filter(i=>!A.includes(i)&&!B.includes(i));
const oscillator=solo.slice(96,99);
const mean=oscillator[0].phase.map((v,i)=>(v+oscillator[1].phase[i]+oscillator[2].phase[i])/3);
const signals=oscillator.map(s=>s.phase[tips[0]]);
const sorted=signals.slice().sort((x,y)=>x-y);
const threshold=oscillator[2].phase[src(tips[0])]+(sorted[0]+sorted[1])/2;
const translate=s=>({cells:s.cells.map((_,i)=>s.cells[src(i)]),phase:s.phase.map((_,i)=>s.phase[src(i)])});
const pop=(c,sites)=>sites.reduce((v,i)=>v+c[i],0);
function trial(a,b,mode,n,trigger=-1,limit=threshold){
  const u=oscillator[a],v=translate(oscillator[b]);
  const combined=mode==='live'||mode==='native';
  let s=combined?{cells:u.cells.map((x,i)=>x|v.cells[i]),phase:u.phase.map((x,i)=>x+v.phase[i])}:v;
  let read='',send='',minMargin=Infinity,firstOutside=-1;
  for(let t=0;t<n;t++){
    if(t===trigger)for(const i of taps(X))s.cells[i]^=1;
    const c=s.cells,m=mask(s.phase);
    const extra=mode==='mean'?mean:mode==='replay'?oscillator[(a+t)%3].phase:null;
    if(extra)for(const i of B)m[i]=Math.cos(s.phase[i]+extra[i])>=0;
    for(const i of tips){
      const h=s.phase[i]+(extra?extra[i]:0);
      if(mode!=='native')m[i]=h<=limit;
      minMargin=Math.min(minMargin,Math.abs(h-limit));
    }
    if(outside.some(i=>c[i])){firstOutside=t;break}
    read+=pop(c,B);
    if(combined)send+=pop(c,A);
    s=advance(s,m);
  }
  return {read,send,firstOutside,minMargin};
}
function scan(){
  console.log('signals',signals,'threshold',threshold,'band',sorted[1]-sorted[0]);
  for(let a=0;a<3;a++){
    for(const mode of ['native','live','cut','mean','replay']){
      const r=trial(a,0,mode,480);
      console.log(a,mode,'outside',r.firstOutside,'A',r.send.slice(-12),'B',r.read.slice(0,18),r.read.slice(-12),'drops',r.read.split('6').length-1,'margin',r.minMargin);
    }
  }
}
if(require.main===module)scan();
module.exports={trial,threshold,oscillator,B,A,tips,signals,translate,mean};
