import {readFileSync} from 'node:fs';
import {deepStrictEqual,ok} from 'node:assert';
import net from 'node:net';
import {living,material} from '../docs/frankenbolt/critical.mjs';
import {random} from '../docs/frankenbolt/habitat.mjs';
import {birth,sense} from '../docs/frankenbolt/tissue.mjs';

const {board,restart,seeds,challenge}=JSON.parse(readFileSync(0,'utf8'));
let attempts=0;
net.Socket.prototype.connect=globalThis.fetch=()=>{attempts++;throw Error('offline');};
const n=board.bonds.length, zero=()=>Array(n).fill(0);
const native=Math.exp(-.1/board.body.recovery);
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const norm=a=>Math.hypot(...a);
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
const transmission=z=>1/(1+5*z*z);
function correlation(a,b){
  const u=mean(a),v=mean(b);
  const x=a.map(k=>k-u),y=b.map(k=>k-v);
  return x.reduce((s,t,i)=>s+t*y[i],0)/(norm(x)*norm(y)||1);
}
function sample(mat,brain,light){
  mat.before(brain.strain);
  const a=sense(board,brain,{light,velocity:[0,0],acceleration:[0,0]},.1,{freeze:true});
  mat.after(brain.strain);
  return a;
}
function restore(c){
  const mat=material(board,c.gain,c.flaw,'bend',c.z);
  mat.energy.splice(0,n,...c.energy);
  return {mat,brain:structuredClone(c.brain)};
}
function continueRun({mat,brain}){
  const actions=[];
  for(let t=0;t<27;t++)actions.push(sample(mat,brain,t%9<3?65:20));
  return structuredClone({actions,z:mat.z,energy:mat.energy,strain:brain.strain});
}
if(restart){
  console.log(JSON.stringify(continueRun(restore(restart))));
  process.exit(0);
}
function perturb(c,rest=false){
  const twin=()=>rest?{mat:material(board,c.gain,c.flaw,'fixed',c.z),brain:birth(board,1)}:restore(c);
  const a=twin(),b=twin(),eps=1e-8;
  b.brain.strain=b.brain.strain.map(x=>x+eps);
  const ratio=[];
  for(let t=0;t<10;t++){
    const light=rest?20:t<4?60:20;
    sample(a.mat,a.brain,light);sample(b.mat,b.brain,light);
    ratio.push(norm(diff(b.brain.strain,a.brain.strain))/(eps*Math.sqrt(n)));
  }
  return ratio;
}
let checkpoint,continuation;
function develop(seed,gain,flaw,mode){
  const h=living(board,seed,gain,flaw,mode),rng=random(seed*773);
  const trace=[], load=zero();
  for(let k=0;k<32;k++){
    const short=rng()<.5,duration=short?3:12;
    const gap=12+Math.floor(10*rng());
    for(let t=-gap-duration;t<22;t++){
      const lamp=t<0&&t>=-duration?60:20;
      h.tick({lamp:mode==='dark'?20:lamp,noise:mode==='dark'?0:rng()-.5,brake:mode!=='dark'&&short&&t===5});
      for(let j=0;j<n;j++)load[j]+=h.brain.strain[j]**2;
    }
    const z=h.mat.z;
    ok(z.every(Number.isFinite)&&h.mat.energy.every(v=>v>0&&v<=1));
    if(mode==='bend'&&[0,3,7,15,31].includes(k)){
      const c={gain,flaw,z:z.slice(),energy:h.mat.energy.slice(),brain:structuredClone(h.brain)};
      const driven=perturb(c),quiet=perturb(c,true);
      trace.push({block:k+1,bend:norm(z)/Math.sqrt(n),reserve:mean(c.energy),
        driven10:driven.at(-1),rest10:quiet.at(-1)});
      if(seed===1001&&gain===1.28&&k===31){
        checkpoint=c;
        continuation=continueRun(h);
        deepStrictEqual(continuation,continueRun(restore(c)));
        h.mat.z.splice(0,n,...c.z);
        h.mat.energy.splice(0,n,...c.energy);
        Object.assign(h.brain,c.brain);
      }
    }
  }
  return {z:h.mat.z,trace,load,cost:h.brain.cost};
}
// Balanced probe. Only the evaluator sees the interval and held-out labels.
// All material arms start with the same empty state, then run continuously.
function probe(seed,gain,z,mode='fixed',gapPair){
  const rng=random(seed*1693),mat=material(board,gain,zero(),mode,z);
  const brain=birth(board,seed),sets=[[],[]],test=[];
  let first;
  for(let k=0;k<48;k++){
    const held=k>=24;
    if(k%2===0)first=Number(rng()<.5);
    const label=k%2===0?first:1-first;
    const width=gapPair?gapPair[label]:label?(held?11:12):(held?4:3);
    const base=held?24+6*rng():20;
    const gap=13+Math.floor(8*rng());
    for(let t=-gap-width;t<=0;t++){
      const lamp=t<0&&t>=-width?base*3:base;
      sample(mat,brain,lamp+(rng()-.5)*(held?3:1));
    }
    const x=brain.strain.slice();
    if(held)test.push({label,x});else sets[label].push(x);
  }
  const centres=sets.map(group=>zero().map((_,i)=>mean(group.map(x=>x[i]))));
  const local=zero();
  let hits=0;
  for(const {label,x} of test){
    const a=diff(x,centres[label]),b=diff(x,centres[1-label]);
    hits+=Number(norm(a)<norm(b));
    for(let i=0;i<n;i++)local[i]+=Math.sign(Math.abs(b[i])-Math.abs(a[i]))/48;
  }
  return {hits,local,separation:norm(diff(...centres))};
}
function sweep(seed,gain){
  const rng=random(seed*349),flaw=zero().map(()=>.001*(2*rng()-1));
  const frozen=develop(seed,gain,flaw,'fixed');
  const bent=develop(seed,gain,flaw,'bend');
  const z=bent.z, map=z.map(transmission), uniform=Math.sqrt((1/mean(map)-1)/5);
  const shuffled=z.slice();
  for(let i=n-1;i>0;i--){
    const j=Math.floor(rng()*(i+1));
    [shuffled[i],shuffled[j]]=[shuffled[j],shuffled[i]];
  }
  const arms={fixed:flaw,local:z,uniform:zero().fill(uniform),shuffled};
  const results=Object.fromEntries(Object.entries(arms).map(([k,v])=>[k,probe(seed,gain,v)]));
  const reference=probe(seed,native,zero(),'native');
  const loss=diff(reference.local,results.fixed.local);
  const size=z.map(Math.abs);
  const dark=living(board,seed,gain,flaw,'bend');
  for(let t=0;t<1400;t++)dark.tick({lamp:20});
  const summary={native:reference.hits,lossCorrelation:correlation(size,loss),
    loadCorrelation:correlation(size,frozen.load),quietBend:norm(dark.mat.z)/Math.sqrt(n),
    rms:norm(z)/Math.sqrt(n),transmission:mean(map),fixedCost:frozen.cost,liveCost:bent.cost};
  for(const [key,value] of Object.entries(results))summary[key]=value.hits;
  return {seed,gain,summary,trace:bent.trace,z,loss,
    restBefore:perturb({gain,flaw,z:flaw},true).at(-1),
    restAfter:bent.trace.at(-1).rest10,drivenAfter:bent.trace.at(-1).driven10};
}
if(challenge){
  const out=[];
  for(const {seed,gain,z} of challenge){
    const rng=random(seed*919), shuffled=z.slice();
    for(let i=n-1;i>0;i--){
      const j=Math.floor(rng()*(i+1));
      [shuffled[i],shuffled[j]]=[shuffled[j],shuffled[i]];
    }
    const uniform=zero().fill(Math.sqrt((1/mean(z.map(transmission))-1)/5));
    for(const pair of [[5,6],[9,10],[14,15]]){
      const item={seed,gain,pair};
      for(const [name,map] of Object.entries({local:z,uniform,shuffled,flat:zero()})){
        item[name]=probe(seed+6000,gain,map,'fixed',pair).hits;
      }
      out.push(item);
    }
  }
  console.log(JSON.stringify(out));
  process.exit(0);
}
const rows=[],summary={};
for(const gain of [native,1,1.12,1.28,1.5]){
  const group=seeds.map(seed=>sweep(seed,gain));
  rows.push(...group);
  const item={};
  for(const key of Object.keys(group[0].summary)){
    const avg=mean(group.map(r=>r.summary[key]));
    item[key]=['fixed','local','native','uniform','shuffled'].includes(key)?avg*seeds.length:avg;
  }
  for(const key of ['restBefore','restAfter','drivenAfter'])item[key]=mean(group.map(r=>r[key]));
  summary[gain.toFixed(3)]=item;
}
deepStrictEqual(attempts,0);
console.log(JSON.stringify({checkpoint,continuation,summary,rows,attempts}));

