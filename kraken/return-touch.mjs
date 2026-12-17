// node kraken/return-touch.mjs from root. Isolated replay only.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {Cortex} from '../docs/kraken/free.js';
import {nodes,N,donors} from './touch-donors.mjs';
const {lobes,a}=await donors(),k=95;
a[60].touch[5][3]=1;
assert(a.slice(k).every(s=>!s.touch[5][3]));
const src=readFileSync('docs/kraken/free.js','utf8');
const term='const lateral = .09*';
assert.equal(src.split(term).length,2);
const probe=src.replace(term,'const lateral = this.current(i,id)+.09*');
const edge='e.weight*history[e.delay-1][e.from]';
assert.equal(probe.split(edge).length,2);
const instrument=probe.replace(edge,'this.edge(i,id,e,history[e.delay-1][e.from])*e.weight');
const {Cortex:Probe}=await import('data:text/javascript;base64,'+Buffer.from(instrument).toString('base64'));
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const rms=(x,y)=>Math.sqrt(mean(x.map((v,t)=>(v-y[t])**2)));
const amp=x=>2*Math.hypot(...[Math.sin,Math.cos].map(f=>
  mean(x.map((v,t)=>(v-mean(x))*f(2*Math.PI*15*t/N)))));
const before=new Cortex(nodes);
before.lobes=lobes;
for(const s of a.slice(0,k))before.step(s);
function simulate(cut,delay,length,i=5,j=3,route=null,scale=1){
  const c=new Probe(nodes),jet=[],loop=[],receptor=[];
  c.lobes=structuredClone(before.lobes);
  let t=k;
  c.current=(arm,id)=>cut&&t===k&&arm===5&&id===28?-.09*scale:0;
  c.edge=(arm,id,e,v)=>route&&arm===5&&e.from===3&&route.ids.includes(id)&&
    (route.all||t===k+3)?route.source.receptor[t-k-e.delay]??v:v;
  for(;t<N;t++){
    let s=a[t];
    if(t>=k+delay && t<k+delay+length){
      s={...s,touch:s.touch.map(row=>row.slice())};
      s.touch[i][j]=1;
    }
    jet.push(c.step(s).jet);
    receptor.push(c.lobes[5].history[0][3]);
    loop.push(mean(c.lobes.map(l=>l.history[0][25])));
  }
  return {jet,loop,receptor};
}
const ref=simulate(false,0,0),broken=simulate(true,0,0);
const previous=JSON.parse(readFileSync('kraken/results/phase-window.json'));
assert(rms(ref.jet,previous.touch.base.slice(k))<1e-10);
const early=(x,y)=>rms(x.jet.slice(0,100),y.jet.slice(0,100));
assert(Math.abs(early(ref,broken)-previous.touch.scan[k-60].rms)<1e-10);
const tail=x=>x.slice(-100);
function compare(delay,length){
  const x=simulate(false,delay,length),y=simulate(true,delay,length);
  assert.deepEqual(x.jet.slice(0,delay),ref.jet.slice(0,delay));
  assert.deepEqual(y.jet.slice(0,delay),broken.jet.slice(0,delay));
  return {delay,length,early:early(x,y),between:rms(tail(x.jet),tail(y.jet)),
    intactError:rms(tail(x.jet),tail(ref.jet)),cutError:rms(tail(y.jet),tail(ref.jet)),
    intactAmp:amp(tail(x.jet)),cutAmp:amp(tail(y.jet)),loopError:rms(tail(y.loop),tail(ref.loop))};
}
const out={original:compare(0,0),rows:[]};
for(const length of [1,5,25,N-k])for(let d=0;d<=100;d++)
  out.rows.push(compare(d,length));
assert(Math.abs(out.rows.find(r=>r.delay===0&&r.length===N-k).early-previous.future.only53[1])<1e-10);
console.log(out.original);
for(const length of [1,5,25,N-k]){
  const rows=out.rows.filter(r=>r.length===length);
  console.log(length,rows[10],rows.sort((x,y)=>x.cutError-y.cutError)[0]);
}
// Exploratory follow-up. Exchange one receptor's messages in both directions.
const saved=simulate(true,2,1);
out.reconnect=[];
for(const all of [false,true])for(const ids of [[4],[20],[25],[4,20],[4,25],[20,25],[4,20,25]]){
  const remove=simulate(true,2,1,5,3,{source:broken,ids,all});
  const inject=simulate(true,2,0,5,3,{source:saved,ids,all});
  out.reconnect.push({ids,all,remove:rms(tail(remove.jet),tail(ref.jet)),
    inject:rms(tail(inject.jet),tail(ref.jet))});
}
out.durations=Array.from({length:12},(_,i)=>compare(2,i+1));
out.address=[];
for(let i=0;i<8;i++)for(let j=0;j<8;j++){
  if(a[k+2].touch[i][j])continue;
  const r=simulate(true,2,1,i,j);
  out.address.push([i,j,rms(tail(r.jet),tail(ref.jet))]);
}
// Check the actual two recorded neighbour substitutions as well as a dose sweep.
const previousReplies=JSON.parse(readFileSync('kraken/results/lateral.json')).dose;
out.doses=[];
for(const scale of [.85,.9,1,1.1,1.2,...previousReplies.filter(r=>r.tick===95)
    .map(r=>r.original-r.replacement)]){
  const error=(delay,length,j)=>rms(tail(simulate(true,delay,length,5,j,null,scale).jet),tail(ref.jet));
  out.doses.push({scale,absent:error(0,0,3),tap:error(2,1,3),longer:error(2,2,3),next:error(2,1,4)});
}
out.trace={ref,broken,saved};
const pin=out.reconnect.find(r=>!r.all&&r.ids.length===1&&r.ids[0]===4);
assert(pin.inject<.002&&pin.remove>.3);
assert(out.rows.filter(r=>r.cutError<.30).length===1);
writeFileSync('kraken/results/return-touch.json',JSON.stringify(out,null,1)+'\n');
