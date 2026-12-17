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

const river=json('kraken/results/river-counts.json').filter(r=>r.seed===126&&r.position===0);
assert.deepEqual(river.map(r=>r.history),['balanced','reverse']);
const tape=Array.from({length:500},()=>{sea.step();return sea.last;});
sea.close();
function events(count,seed){
  const list=count.flatMap((row,source)=>Array.from({length:256},(_,i)=>({
    source,pass:row.map(n=>i<n)})));
  for(let n=list.length-1;n>0;n--){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const k=Math.floor((n+1)*seed/4294967296);
    [list[n],list[k]]=[list[k],list[n]];
  }
  return list;
}
const results=[];
for(const mode of ['glands','fixed'])for(const seed of [31,79,141]){
  for(const site of [0,1]){
    const c=new Cortex(nodes,g);
    if(mode==='fixed')c.cut.rates=Array(8).fill(g.rate);
    let time=0;
    function block(q){
      for(const event of events(q.fit,seed+time)){
        for(let n=0;n<8;n++){
          const cue=n===0?sources[event.pass[site]?0:1]:-1;
          c.step(sample(tape[time++%500],cue,n===1&&event.source===0));
        }
      }
    }
    function evaluate(q){
      const w=receptor(c).weights.slice(3);
      let total=0;
      // The preceding six blank ticks leave these three tip channels at zero.
      // Check the analytical weighted score against two actual frozen forecasts.
      for(let index=0;index<2;index++){
        const probe=new Cortex(nodes,g);probe.lobes=structuredClone(c.lobes);probe.cut.freeze=true;
        probe.step(sample(tape[time%500],sources[index]));
        assert.equal(receptor(probe).forecast,w[index]);
      }
      for(const e of events(q.test,seed+501)){
        total+=(w[e.pass[site]?0:1]-Number(e.source===0))**2;
      }
      return {w,mse:total/512};
    }
    block(river[0]);
    const before=evaluate(river[0]),frozen=evaluate(river[1]);
    block(river[1]);
    results.push({mode,seed,site,before,frozen,adapted:evaluate(river[1])});
  }
}
console.log(JSON.stringify(results));
writeFileSync('kraken/results/river-switch.json',JSON.stringify(results,null,2)+'\n');
