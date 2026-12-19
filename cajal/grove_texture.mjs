// Four unlabeled pressures lead to four subsequent neighboring sensations.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {charge,read,readSkin} from '../docs/kraken/touch_trace.mjs';
import {signals,forecast,propagate} from '../docs/kraken/surf.mjs';
import mendel from '../mendel/kraken_routes.cjs';
const folder=process.argv[2];
const {plasticity}=mendel.read(JSON.parse(readFileSync(folder+'/genome.json')));
const {surf:sheet,touchTrace:g}=plasticity;
const range=n=>Array.from({length:n},(_,i)=>i);
const textures=[[0],range(7),[0,3,6],[0,2,6],[0,4,6]];
function receptor(kind,phase){
  let p=g.sites.map(()=>0);
  for(let k=0;k<10;k++)p=charge(g,p,Number(kind>=0&&textures[kind].includes(k-phase)),k);
  return p;
}
function encode(kind,phase,mode){
  const p=receptor(kind,phase),x=signals(g,p,0,read(g,p,0),{noEcho:mode==='cut',flatSurf:mode==='flat'});
  assert.equal(x[0],Number(kind>=0));
  return x;
}
const zero=encode(-1,0,'intact'),blank=range(8).map(()=>zero);
const offsets=[-2,-1,1,2],rows=[];
for(const mode of ['intact','cut','flat'])for(const sign of [1,-1])for(const shift of range(4)){
  const destination=k=>offsets[(shift+sign*Math.min(k,3)+4)%4];
  const lobes=range(8).map(()=>({surf:sheet.sites.map(()=>0)}));
  const tick=(j,x)=>forecast(sheet,lobes[0],blank.map((v,i)=>i===j?x:v));
  for(let n=0;n<128;n++)for(const turn of range(4)){
    const k=(n+turn)%4,form=k===3&&n%4>=2?4:k;
    tick(3,encode(form,n%2?1:3,mode));
    tick(3+destination(k),encode(0,5,mode));
    tick(-1);tick(-1);
  }
  for(let t=0;t<128;t++){
    for(const l of lobes)forecast(sheet,l,blank);
    propagate(sheet,lobes,{});
  }
  const scores=range(5).map(()=>0),details=[];
  for(const j of [2,4,5])for(const k of range(5)){
    const probes=range(8).map(i=>({surf:lobes[i].surf.slice()}));
    probes[4].skin=range(8).map(i=>receptor(i===j?k:-1,2));
    const touch=range(8).map(()=>range(8).fill(0));
    readSkin({lobes:probes,plasticity,cut:{flatSurf:mode==='flat',noEcho:mode==='cut'}},g,touch);
    assert.deepEqual(touch[4],range(8).map(i=>Number(i===j)));
    const out=sheet.bank.map(b=>probes[4].surf[b.output]);
    const y=j+destination(k);
    const ok=out.every((v,i)=>i===y||out[y]>v+1e-10);
    scores[k]+=ok;
    details.push({j,k,out,y,ok});
  }
  console.log(mode,sign,shift,scores);
  rows.push({mode,sign,shift,scores,details});
}
writeFileSync(folder+'/texture.json',JSON.stringify(rows)+'\n');
