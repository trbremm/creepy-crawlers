// Independent paired worlds. The live field never receives a goal index.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {charge,read,readSkin} from '../docs/kraken/touch_trace.mjs';
import {forecast,propagate,signals} from '../docs/kraken/surf.mjs';
import mendel from '../mendel/kraken_routes.cjs';
const folder=process.argv[2];
const genome=JSON.parse(readFileSync(folder+'/genome.json'));
const {plasticity}=mendel.read(genome);
const {touchTrace:g,surf:sheet}=plasticity;
const range=n=>Array.from({length:n},(_,i)=>i);
const start=()=>range(8).map(()=>({surf:sheet.sites.map(()=>0)}));
const cue=(j,a,b,s)=>s===1?[[j,a],[j+1,b]]:[[j,b],[j+1,a]];
const goal=(j,s)=>s===1?j+2:j-1;
function skin(e){
  return range(8).map(i=>{
    let p=g.sites.map(()=>0);
    for(let k=0;k<10;k++)p=charge(g,p,Number(e.some(([j,t])=>i===j&&k===t)),k);
    return p;
  });
}
function features(e,flat=false){
  return skin(e).map(p=>signals(g,p,0,read(g,p,0),{flatSurf:flat}));
}
const blank=features([]);
function plane(lobes,index,x,isolateSurf){
  for(let i=0;i<8;i++){
    const l=lobes[i];
    if(isolateSurf&&i!==index)continue; // other seven arms rest at zero during isolated lessons
    forecast(sheet,l,i===index?x:blank);
  }
  propagate(sheet,lobes,{isolateSurf});
}
function school(seed,world,open,flat=false){
  const lobes=start(),j=seed%3+2;
  let state=seed;
  const coin=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)>>>24);
  for(let n=0;n<256;n++){
    const a=coin()%3+1,b=coin()%3+7,first=coin()%2?1:-1;
    for(const s of [first,-first]){
      for(const e of [cue(j,a,b,s),[[goal(j,s*world),coin()%9+1]],[],[]]){
        plane(lobes,0,features(e,flat),!open);
      }
    }
  }
  return lobes;
}
const tests=[];
for(let j=1;j<=5;j++)for(let a=1;a<9;a++)for(let b=a+1;b<=9;b++){
  if(a<=3&&b>=7)continue;
  for(const s of [-1,1])tests.push({j,a,b,s,x:features(cue(j,a,b,s))});
}
function score(p,world,mode='intact'){
  const r={n:0,correct:0,ties:0,peak:0,fast:0,fastPeak:0,min:Infinity};
  for(const {j,a,b,s,x} of tests){
    const v=mode==='swap'?features(cue(j,a,b,-s)):mode==='flat'?features(cue(j,a,b,s),true):x;
    const out=forecast(sheet,{surf:p.slice()},v);
    const y=goal(j,s*world),d=out[y]-out[goal(j,-s*world)];
    const peak=out.every((q,i)=>i===y||out[y]>q+1e-10);
    r.n++;r.correct+=d>1e-10;r.ties+=Math.abs(d)<=1e-10;
    r.peak+=peak;
    if(b-a===1){r.fast++;r.fastPeak+=peak;}
    r.min=Math.min(r.min,d);
  }
  return r;
}
const rows=[];
for(const seed of [31,57,89])for(const world of [1,-1]){
  for(const condition of ['isolated','open','flat']){
    const lobes=school(seed,world,condition==='open',condition==='flat');
    if(condition==='isolated'&&seed===31)writeFileSync(folder+'/source'+world+'.json',JSON.stringify(lobes[0].surf)+'\n');
    if(condition==='isolated')assert(lobes[4].surf.every(v=>v===0));
    for(let t=0;t<=256;t++){
      if([0,1,2,3,4,8,16,32,64,128,256].includes(t)){
        const p=lobes[4].surf;
        if(t<4&&condition!=='open')assert(p.every(v=>v===0));
        const scoreNow=score(p,world,condition==='flat'?'flat':'intact');
        const row={seed,world,condition,t,...scoreNow};
        if(t===256){
          row.swap=score(p,world,'swap');
          const erased=p.slice();
          for(const {slow} of sheet.bank)for(const i of slow)erased[i]=0;
          row.erase=score(erased,world);
          const intact=structuredClone(lobes);
          intact[4].skin=skin(cue(1,4,5,1));
          const touch=range(8).map(()=>range(8).fill(0));
          readSkin({lobes:intact,plasticity,cut:{isolateSurf:true}},g,touch);
          const expected=forecast(sheet,{surf:p.slice()},features(cue(1,4,5,1)));
          assert.deepEqual(sheet.bank.map(b=>intact[4].surf[b.output]),expected);
          row.example=expected;
          if(seed===31&&condition==='isolated')writeFileSync(folder+'/arm'+world+'.json',JSON.stringify(p)+'\n');
          console.log(seed,world,condition,row.correct,row.peak,row.fastPeak,row.min);
        }
        rows.push(row);
      }
      plane(lobes,0,blank,false);
    }
  }
}
writeFileSync(folder+'/ring.json',JSON.stringify(rows)+'\n');
