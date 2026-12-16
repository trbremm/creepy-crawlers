import {trial} from './aster_twin.mjs';
import {develop as survival} from '../volumes/aster_survival.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const command=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
const digestRow=r=>[command(r),r.aster.error,r.nested];
function census(roots){
  return {roots:roots.filter(h=>h.children).length,
    children:roots.flatMap(h=>h.children??[]).filter(h=>h.children).length};
}

export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example;
  for(const name of ['parent','nested','blocked','shallow','prebuilt','swap']){
    const make=()=>grow(board,undefined,name==='parent'?survival:undefined);
    const brain=make(),history=[];
    const cut=name==='parent'?{}:{[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const packet={...p,t:history.length/10};
      const r=brain.sense(packet,cut);
      if(name==='parent')packets.push(structuredClone(packet));
      history.push({r,packet});
      if(history.length===90&&name==='nested'&&q.check)checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},180);
    const end=brain.save();
    Object.assign(result,census(end.trees??[]));
    result.active=history.filter(h=>h.r.nested?.pressure>0).length;
    if(checkpoint){
      const tail=history.slice(90);
      restart={saved:checkpoint,packets:tail.map(h=>h.packet),expected:hash([tail.map(h=>h.r),end])};
      example=history.map(h=>digestRow(h.r));
    }
    const copy=make();
    const fixed=name==='parent'?history.map(h=>h.r):packets.map(p=>copy.sense(p,cut));
    result.commands=fixed.map(command);
    result.fixed=Math.sqrt(fixed.slice(1).reduce((s,r)=>s+r.aster.error,0)/179);
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.parent.first)))throw Error('birth');
  return {lives,restart,example};
}
