// Isolated organ assay. Directions are continuous, no movement is simulated.
import {readFileSync} from 'node:fs';
import {ink,align,association} from '../volumes/compass-ink.mjs';
const board=JSON.parse(readFileSync(0,'utf8'));
const zero=Array(18).fill(0),v=[0,0,0,0];
function run(cut,rate=board.rate){
  const a=ink({...board,rate},cut);
  let ack=null;
  for(let i=0;i<500;i++){
    const m=a.mark(zero,v,i*2.39,{panel:true,ack});
    ack=m.id;
  }
  const saved=a.save();
  const q=ink(board,{freeze:true},saved);
  let sum=0;
  for(let j=0;j<90;j++){
    const h=j*2*Math.PI/90+.019;
    sum+=align(q.mark(zero,v,h).line,h);
  }
  return {updates:saved.hand.lessons,mean:sum/90};
}
function exchange(deaf,sign){
  const a=ink(board),b=ink(board,{deaf});
  const first=a.mark(zero,v,sign*.91);
  const reply=b.mark(zero,v,1.3,{peer:first.rgb});
  // Hold sender state fixed on return. Only the partner's reply changes.
  const back=ink(board).mark(zero,v,0,{peer:[...reply.rgb.slice(0,3),0,0,reply.rgb[5]]});
  return {reply:reply.rgb,back:back.rgb};
}
function contingency(shift,cut={}){
  const m=association(board,null,cut);
  let seed=501;
  const a=Array.from({length:601},()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296));
  const mask=Array(25).fill(true);
  let error=0;
  for(let i=1;i<=600;i++){
    const x=Array(25).fill(0);
    x[0]=a[i];x[6]=a[(i-1+shift)%600];
    const e=m.step(x,mask);
    if(i>400)error+=Math.abs(e[6])/200;
  }
  return error;
}
console.log(JSON.stringify({live:run({}),muted:run({gland:true}),reverse:run({rotate:Math.PI}),
  strong:run({},.015),timed:contingency(0),shifted:contingency(89),frozen:contingency(0,{noLearn:true}),
  linked:[exchange(false,1),exchange(false,-1)],deaf:[exchange(true,1),exchange(true,-1)]}));
