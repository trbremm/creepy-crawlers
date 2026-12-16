import {readFileSync} from 'node:fs';
import {deepStrictEqual} from 'node:assert';
import {pressure} from '../docs/frankenbolt/pressure.mjs';
import {moltingHome} from '../docs/frankenbolt/molt.mjs';
import {random} from '../docs/frankenbolt/habitat.mjs';
import net from 'node:net';

const {board,seeds}=JSON.parse(readFileSync(0,'utf8'));
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('Offline');};

function run(seed,kind,mode){
  const rng=random(seed*117), law=pressure(board,mode);
  const animal=moltingHome(board,seed,null,mode==='cap'?'local':mode==='fixed'?'fixed':law.listen);
  const brain=animal.brain;
  let time=0,firstCap=null,branch=null,hit=0,clear=0,correct=0,chosen=0;
  let distance=0,onsets=0;
  for(let block=0;block<48;block++){
    const test=block>=32;
    const short=rng()<.5,coin=rng()<.5;
    const duration=kind==='hidden'?7:short?(test?4:3):(test?11:12);
    const brake=kind==='repeat'||(kind==='random'?coin:kind==='reverse'?!short:short);
    const base=test?24+6*rng():20;
    const gap=12+Math.floor(10*rng());
    let start,guess;
    for(let t=-gap-duration;t<22;t++){
      if(t===0){
        start=animal.position();
        if(test&&branch?.pools){
          const pool=branch.pools[Number(brain.tag[mode==='self'?branch.k:branch.j]>branch.level)];
          guess=pool[0]*2>pool[1];
          chosen++;correct+=Number(guess===brake);
        }
      }
      if(test&&t===5){
        const pos=animal.position(),d=Math.hypot(pos[0]-start[0],pos[1]-start[1]);
        distance+=d;
        if(brake){hit++;clear+=Number(d>=.11);}
      }
      const prior=branch&&brain.tag[branch.k];
      animal.tick({lamp:t<0&&t>=-duration?base*3:base,noise:rng()-.5,brake:brake&&t===5},{freeze:test});
      const floor=.45*board.material.contraction;
      if(test&&t===0&&branch&&prior<=floor&&brain.tag[branch.k]>floor)onsets++;
      time++;
      if(!firstCap&&brain.rest.includes(.06))firstCap=time;
      if(!branch&&animal.event){
        const k=animal.event.trigger,site=law.sites[k],edge=site.edges.find(e=>e.j===site.winner);
        branch={k,tick:time,block,rest:brain.rest[k],saturated:brain.rest.filter(x=>x===.06).length,
          j:edge?.j,pools:edge?.pools,credit:edge?.credit,level:edge?.level};
      }
    }
  }
  return {seed,kind,mode,branch,firstCap,correct,chosen,onsets,hit,clear,distance,
    newMemory:brain.rest.slice(board.bonds.length),effort:brain.cost};
}
const rows=[],summary={};
for(const kind of ['predictive','reverse','random','hidden','repeat']){
  for(const mode of ['seam','cap','self','fixed','cut','absolute']){
    const trials=seeds.map(seed=>run(seed,kind,mode));
    rows.push(...trials);
    const sum=k=>trials.reduce((v,r)=>v+r[k],0);
    summary[kind+'-'+mode]={grew:trials.filter(r=>r.branch).length,
      beforeCap:trials.filter(r=>r.branch&&(!r.firstCap||r.branch.tick<r.firstCap)).length,
      correct:sum('correct'),chosen:sum('chosen'),onsets:sum('onsets'),clear:sum('clear'),hit:sum('hit'),
      mean_mm:1000*sum('distance')/(16*trials.length)};
    if(mode==='cut')deepStrictEqual(summary[kind+'-cut'].grew,0);
  }
}
deepStrictEqual(attempts,0);
console.log(JSON.stringify({summary,rows,attempts}));
