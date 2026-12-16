// Can the same event be read without allowing the tissue to grow?
import {readFileSync} from 'node:fs';
import {pressure} from '../docs/frankenbolt/pressure.mjs';
import {habitat,random} from '../docs/frankenbolt/habitat.mjs';
import {deepStrictEqual} from 'node:assert';
const board=JSON.parse(readFileSync(new URL('../docs/frankenbolt/newborn.json',import.meta.url)));
const scores={tests:0,hits:0,correct:0,flipped:0,wrongOnset:0,misses:0};
for(let seed=901;seed<=916;seed++)for(const reverse of [false,true]){
  const rng=random(seed*117), law=pressure(board);
  const animal=habitat(board,seed,null,.24,30), brain=animal.brain;
  let probe;
  for(let block=0;block<48;block++){
    const test=block>=32,short=rng()<.5;
    rng();
    const duration=short?(test?4:3):(test?11:12);
    const brake=reverse?!short:short;
    const base=test?24+6*rng():20;
    const gap=12+Math.floor(10*rng());
    for(let t=-gap-duration;t<22;t++){
      const before=probe&&brain.tag[probe.k],trace=probe&&brain.tag[probe.j];
      animal.tick({lamp:t<0&&t>=-duration?base*3:base,noise:rng()-.5,brake:brake&&t===5},{freeze:test});
      if(!test&&!probe){
        const k=law.listen(brain);
        if(k>=0){
          const site=law.sites[k],edge=site.edges.find(e=>e.j===site.winner);
          probe={k,...edge};
        }
      }
      if(!test)continue;
      if(t===0)scores.tests++;
      const floor=.45*board.material.contraction;
      if(probe&&before<=floor&&brain.tag[probe.k]>floor){
        if(t!==0){scores.wrongOnset++;continue;}
        scores.hits++;
        const side=Number(trace>probe.level);
        const predicts=([sum,n])=>sum*2>n;
        scores.correct+=Number(predicts(probe.pools[side])===brake);
        scores.flipped+=Number(predicts(probe.pools[1-side])===brake);
      }else if(t===0)scores.misses++;
    }
  }
  deepStrictEqual(brain.rest.length,107);
}
console.log(JSON.stringify(scores,null,2));
