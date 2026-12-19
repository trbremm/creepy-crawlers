// Independent tank. Only physical ports are visible to the pressure sheet.
import assert from 'node:assert/strict';
import {writeFileSync,readFileSync} from 'node:fs';
import {step} from '../kraken/pressure_only.mjs';
import mendel from '../mendel/pressure_only.cjs';
import {chamber} from '../docs/kraken/pressure.js';
import routes from '../mendel/kraken_routes.cjs';
const folder=process.argv[2];
const read=p=>JSON.parse(readFileSync(p));
const write=(k,x)=>writeFileSync(folder+'/'+k+'.json',JSON.stringify(x)+'\n');
const reference=routes.read(read('kraken/results/pressure-v2/genome.json')).plasticity.pressureOrgan;
const genomes=read(folder+'/genomes.json');
const rounds=[0,3,1,2, 1,0,2,3, 2,1,3,0, 3,2,0,1];
const probes=[[2,.61,1.27],[5,1.31,.69],[7,.83,1.15],[9,1.18,.79]];
const records=[];
const restart=process.argv[3]==='restart';
const saved=restart?read(folder+'/pressures.json'):[];
const challenges=[];
for(const [founder,g] of genomes.entries()){
  let s=mendel.read(g);
  assert.throws(()=>mendel.read({...g,target:1}));
  const fresh=()=>s.sites.map(()=>0);
  for(const mode of restart?['live']:['live','noOutcome','constant','vent','junction']){
    for(let law=0;law<16;law++){
      let p=fresh(),wall={},value=0;

      const tick=(ports=[])=>{
        if(mode==='junction'){
          const u=ports[0];
          const signed=pair=>!u?0:u[0]===pair[1]?u[1]:u[0]===pair[0]?-u[1]:0;
          value=chamber(wall,reference,.11*signed(s.first),.11*(signed(s.second)+(u?.[0]===s.reward?u[1]:0)));
        }else p=step(s,p,ports,mode==='constant');
      };
      let matched=false,clear=false;
      function ask(pair,gap,a,b,rule,delay=3){
        tick([[s.first[pair>>1],a]]);
        for(let j=1;j<gap;j++)tick();
        tick([[s.second[pair&1],b]]);
        tick();tick();
        const d=mode==='junction'?value:p[s.out[1]]-p[s.out[0]];
        const action=Math.abs(d)<1e-6?-1:Number(d>0);
        const correct=action===((rule>>pair)&1);
        for(let j=1;j<delay;j++)tick();
        if(delay)tick([[s.reward,mode==='noOutcome'?0:correct?1:-1]]);
        for(let j=0;j<(matched&&delay?78-delay:30);j++)tick();
        return {pair,action,correct,d};
      }
      const history=[];
      function learn(rule,skip=-1,delay=3){
        for(const [j,key] of rounds.entries()){
          if(key===skip)continue;
          if(clear)for(const i of s.echo)p[i]=0;
          const result=ask(key,3+j%2,1,1,rule,delay);
          history.push({...result,slow:s.slow.map(i=>p[i])});
        }
      }
      function test(rule,rest=0){
        const copy=JSON.stringify({p,wall});
        for(let t=0;t<rest;t++)tick();
        const start=JSON.stringify({p,wall});
        const exams=[];
        for(const [gap,a,b] of probes){
          for(let pair=0;pair<4;pair++){
            ({p,wall}=JSON.parse(start));
            if(mode==='vent')for(const i of s.slow)p[i]=0;

            exams.push(ask(pair,gap,a,b,rule,0));
          }
        }
        ({p,wall}=JSON.parse(copy));
        return exams;
      }
      const score=xs=>xs.filter(x=>x.correct).length;
      if(restart){
        const own=saved[founder*16+law],donor=saved[founder*16+15-law];
        p=own.slice();
        const restored=score(test(15-law));
        const swaps=[],novel=[];
        for(let key=0;key<4;key++){
          p=own.slice();
          for(const i of s.slow.slice(2*key,2*key+2))p[i]=donor[i];
          const hits=test(15-law);
          swaps.push([score(hits.filter(x=>x.pair===key)),score(hits.filter(x=>x.pair!==key))]);
          p=fresh();
          learn(law,key);learn(15-law,key);
          const withheld=test(15-law);
          novel.push([score(withheld.filter(x=>x.pair===key)),score(withheld.filter(x=>x.pair!==key))]);
        }
        const delays=version=>{
          s=mendel.read({...g,version});
          return [1,3,6,12,24,48].map(d=>{
            p=fresh();learn(law,-1,d);learn(15-law,-1,d);
            return score(test(15-law));
          });
        };
        const lag=delays(1),slower=delays(2),slowest=delays(3),release=delays(4);
        matched=true;
        const equal=[1,2,3,4].map(delays);
        matched=false;
        clear=true;
        const reset=delays(3);
        s=mendel.read(g);
        challenges.push({founder,law,restored,swaps,novel,lag,slower,slowest,release,equal,reset});
        continue;
      }
      learn(law);
      const first=test(law);
      learn(15-law);
      const second=test(15-law);
      const row={founder,mode,law,first:score(first),second:score(second),
        ties:[...first,...second].filter(r=>r.action<0).length};
      if(mode==='live'){
        saved.push(p.slice());
        row.decay=[100,500,2000,6000].map(t=>score(test(15-law,t)));
        row.history=history;row.exams=[first,second];
      }
      records.push(row);
    }
  }
}
if(restart){
  assert(challenges.every(r=>r.restored===16));
  write('challenges',challenges);
  const sum=f=>challenges.reduce((a,r)=>a+f(r),0);
  for(const name of ['swaps','novel'])console.log(name,[0,1].map(i=>sum(r=>r[name].reduce((a,v)=>a+v[i],0))));
  for(let k=0;k<4;k++)console.log('equal',k,challenges[0].lag.map((_,i)=>sum(r=>r.equal[k][i])));
  for(const name of ['lag','slower','slowest','release','reset'])console.log(name,challenges[0][name].map((_,i)=>sum(r=>r[name][i])));
}else{
  write('pressures',saved);
  write('results',records);
}
for(const mode of new Set(records.map(r=>r.mode))){
  const rows=records.filter(r=>r.mode===mode);
  const sum=(fn,x=rows)=>x.reduce((n,r)=>n+fn(r),0);
  console.log(mode,sum(r=>r.first),sum(r=>r.second),'of',16*rows.length,
    'ties',sum(r=>r.ties),'parity',sum(r=>r.first+r.second,rows.filter(r=>[6,9].includes(r.law))));
  if(mode==='live')console.log('decay',[0,1,2,3].map(i=>sum(r=>r.decay[i])));
}
