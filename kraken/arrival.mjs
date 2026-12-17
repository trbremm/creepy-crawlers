// node kraken/arrival.mjs
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises}=json('kraken/results/relative-phase.json')[0];
const snapshots=[],senses=[],rows=[];
const send=[4,6], saved=JSON.stringify(nodes);
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0]-30)snapshots[t]=sea.save();
  sea.step();
  senses[t]=sea.last;

}
sea.close();
const range=n=>Array.from({length:n},(_,i)=>i);
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
const norm=x=>Math.hypot(...x);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const round=x=>+x.toPrecision(7);
function brain(l){
  const c=new Cortex(nodes);
  c.lobes=l.map(x=>({expected:x.expected.slice(),history:x.history.slice()}));
  return c;
}
// Match the first change in cell 6, solving backwards through the unchanged path.
const gain=(i,j)=>nodes[i].gain*nodes[i].inputs.find(e=>e.from===j).weight;
const at=(t,j)=>snapshots[t].lobes[5].history[0][j];
function required(u,id,target){
  const shift=(t,j,d)=>Math.atanh(at(t,j)+d)-Math.atanh(at(t,j));
  const arrival=u+(id===7?3:2);
  const five=shift(arrival,6,target)/gain(6,5);
  const drive=shift(arrival-1,5,five);
  return (id===5?drive:shift(u+1,7,drive/gain(5,7)))/.09;
}
for(let t=rises[0];t<rises[6];t++){
  const start=t-2;
  for(const size of [.22,.11]){
    const cache=new Map();
    function run(a,b,g){
      const key=[a,b,b?g:0].join('/');
      if(cache.has(key))return cache.get(key);
      const c=brain(snapshots[start].lobes),v=[];
      for(let n=0;n<9;n++){
        const u=start+n;
        send.forEach((i,k)=>{
          const id=k?b:a,msg=snapshots[u].lobes[i].history[0].slice();
          if(id&&u===t+(k?g:0))msg[id]+=required(u,id,size);
          c.lobes[i].history[0]=msg;
        });
        c.step(senses[u]);
        v.push(c.lobes[5].history[0][6]-at(u+1,6));
      }
      cache.set(key,v);
      return v;
    }
    for(const [a,b] of [[7,7],[7,5],[5,7],[5,5]]){
      const err=[];
      for(const gap of [-2,-1,0,1,2]){
        const left=run(a,0,gap),right=run(0,b,gap);
        assert(Math.abs(left[2+(a===7?2:1)]-size)<1e-10);
        assert(Math.abs(right[2+gap+(b===7?2:1)]-size)<1e-10);
        err.push(norm(diff(diff(run(a,b,gap),left),right))/size);
      }
      rows.push({t,size,a,b,err:err.map(round)});
    }
  }
}
for(const size of [.22,.11])for(const path of [77,75,57,55]){
  const panel=rows.filter(r=>r.size===size&&10*r.a+r.b===path);
  const peaks=range(5).map(i=>panel.filter(r=>r.err.indexOf(Math.max(...r.err))===i).length);
  console.log(size,path,peaks,range(5).map(i=>mean(panel.map(r=>r.err[i])).toFixed(4)));
}
assert.equal(JSON.stringify(nodes),saved);
writeFileSync('kraken/results/arrival.json',JSON.stringify(rows)+'\n');
