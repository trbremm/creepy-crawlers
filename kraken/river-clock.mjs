// Frozen probes, no observer or counterfactual enters the swimming animal.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {rates} from '../docs/kraken/forecast.js';
import load from '../docs/tentacle/mujoco.js';
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity:g}=mendel.read(json('kraken/results/glands-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const peak=x=>Math.max(...x.map(Math.abs));
const sources=[4,6],receiver=5,tip=7;
const receptor=c=>c.lobes[receiver].learn[tip];
function sample(s,source=-1,follow=false){
  const touch=s.touch.map(v=>v.slice());
  for(const i of sources)touch[i][tip]=Number(i===source);
  touch[receiver][tip]=Number(follow);
  return {...s,touch};
}


const recorded=json('kraken/results/river.json');
const results=[];
for(const [seed,angle] of [.303,-.512,.774].entries()){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const tape=Array.from({length:500},()=>{sea.step();return sea.last;});
  let state=seed+123;
  function draw(){
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296;
  }
  const cue=Array(500).fill(-1);
  for(let n=10;n<490;n+=3+Math.floor(10*draw()))cue[n]=draw()<.5?4:6;
  for(const src of sources)for(const kind of ['glands','fixed']){
    const w=recorded.find(r=>r.angle===0&&r.src===src&&r.kind===kind).path[11];
    for(const mode of ['own','pool','swap']){
      const c=new Cortex(nodes,g);c.cut.freeze=true;
      const p=receptor(c);
      p.weights.splice(3,2,...(mode==='own'?w:mode==='swap'?w.slice().reverse():[mean(w),mean(w)]));
      const row={angle,src,kind,mode,hits:0,misses:0,falseAlarms:0,quiet:0,squared:0};
      for(let t=0;t<tape.length;t++){
        const expected=cue[t-1]===src;
        const predicted=p.forecast>.5;
        row[expected?(predicted?'hits':'misses'):(predicted?'falseAlarms':'quiet')]++;
        row.squared+=(p.forecast-Number(expected))**2;
        c.step(sample(tape[t],cue[t],expected));
      }
      results.push(row);
    }
  }
}
sea.close();
for(const kind of ['glands','fixed'])for(const mode of ['own','pool','swap']){
  const panel=results.filter(r=>r.kind===kind&&r.mode===mode);
  console.log(kind,mode,['hits','misses','falseAlarms','quiet','squared'].map(k=>panel.reduce((s,r)=>s+r[k],0)));
}
writeFileSync('kraken/results/river-clock.json',JSON.stringify(results,null,2)+'\n');
