// node kraken/tip-match.mjs from repo root. Only Sea generates the tape.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';

const json=p=>JSON.parse(readFileSync(p));
const fixture=json('kraken/results/tip-pairing.json');
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const send=[4,6], sites=[7,6], modes=['natural','independent','low','high'];
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const sub=(x,y)=>x.map((v,i)=>v-y[i]);
const rms=x=>Math.hypot(...x)/Math.sqrt(x.length);
const distance=(x,y)=>rms(sub(x,y));
const endpoints=['cell7','cell6','field','torque'];
const saved=JSON.stringify(nodes);

function effects([none,left,right,both],key){
  const solo=[distance(left[key],none[key]),distance(right[key],none[key])];
  const paired=[distance(both[key],right[key]),distance(both[key],left[key])];
  return {solo,paired,combined:distance(both[key],none[key])};
}

function study(rotation){
  sea.reset();
  const c=Math.cos(rotation),s=Math.sin(rotation);
  if(rotation)sea.food.forEach(([x,z],i)=>sea.place(i,[x*c-z*s,z*c+x*s]));
  const states=[],tape=[],rises=[],rows=[],zeros=[];
  let previous=0;
  for(let t=0;t<4000;t++){
    if(t>=400)states[t]=structuredClone(sea.brain.lobes);
    sea.step();
    tape[t]=sea.last;
    if(t>=400 && previous<=.5 && sea.cmd.jet>.5 &&
       (!rises.length||t-rises.at(-1)>=18))rises.push(t);
    previous=sea.cmd.jet;
    if(rises.length>=7 && t>=rises[6]+9)break;
  }
  const window=rises.length>=7?[rises[0],rises[6]]:[fixture[0].t,fixture.at(-1).t+1];
  const checks={identity:0,exchange:0,maxIdentity:0,maxExchange:0,maxRelativeError:0};
  function compare(x,y,key){
    checks[key]++;
    const name=key==='identity'?'maxIdentity':'maxExchange';
    for(const k of ['field','torque'])
      checks[name]=Math.max(checks[name],...sub(x[k],y[k]).map(Math.abs));
    assert(checks[name]<1e-12);
  }
  for(let t=window[0];t<window[1];t++){
    if(send.some(i=>sites.some(j=>tape[t].touch[i][j])))continue;
    // The receiver reads only history[0] from each neighbour, before step.
    // Replace both rows every tick so no response can return via a sender.
    function run(a,b,streams){
      const brain=new Cortex(nodes);
      brain.lobes=states[t].map(l=>({history:l.history.slice(),expected:l.expected.slice()}));
      const out={field:[],torque:[],cell7:[],cell6:[],streams:[[],[]]};
      for(let n=0;n<10;n++){
        send.forEach((i,k)=>{
          const h=brain.lobes[i].history;
          if(streams)h[0]=streams[k].slice(n*32,n*32+32);
          else out.streams[k].push(...h[0]);
        });
        let input=tape[t+n];
        if(!n&&!streams){
          const touch=input.touch.map(v=>v.slice());
          if(a)touch[4][a]=1;
          if(b)touch[6][b]=1;
          input={...input,touch};
        }
        out.torque.push(...brain.step(input).torque[5]);
        const field=brain.lobes[5].history[0];
        out.field.push(...field);
        out.cell7.push(field[7]);
        out.cell6.push(field[6]);
      }
      return out;
    }
    const play=streams=>run(null,null,streams);
    function record(a,b){
      const trial=run(a,b);
      compare(trial,play(trial.streams),'identity');
      return trial;
    }
    const none=record(),base=none.streams;
    const solo=send.map((_,k)=>sites.map(j=>k?record(null,j):record(j,null)));
    const deltas=solo.map((list,k)=>list.map(x=>sub(x.streams[k],base[k])));
    const sizes=deltas.map(list=>list.map(rms));
    const targets={low:Math.min(...sizes.flat()),high:Math.max(...sizes.flat())};
    if(!targets.low)zeros.push({t,sizes});
    const pairs=sites.map(a=>sites.map(b=>record(a,b)));
    for(const mode of modes){
      const natural=mode==='natural',target=targets[mode];
      if(target!==undefined&&!targets.low)continue;
      const streams=deltas.map((list,k)=>list.map(d=>{
        const gain=target===undefined?1:target/rms(d);
        const row=d.map((v,i)=>base[k][i]+v*gain);
        if(target!==undefined){
          const err=Math.abs(distance(row,base[k])/target-1);
          checks.maxRelativeError=Math.max(checks.maxRelativeError,err);
          assert(err<1e-10);
        }
        return row;
      }));
      function clamp(x,y){
        const result=play([x,y]);
        compare(result,play([y,x]),'exchange');
        return result;
      }
      const singles=natural?solo:streams.map((list,k)=>list.map(x=>
        k?clamp(base[0],x):clamp(x,base[1])));
      for(const [i,a] of sites.entries())for(const [j,b] of sites.entries()){
        const both=natural?pairs[i][j]:clamp(streams[0][i],streams[1][j]);
        const trials=[none,singles[0][i],singles[1][j],both];
        const e=Object.fromEntries(endpoints.map(k=>[k,effects(trials,k)]));
        if(!rotation&&natural)assert.deepEqual({t,a,b,...e.torque},fixture[rows.filter(r=>r.mode==='natural').length]);
        rows.push({t,a,b,mode,sizes:[sizes[0][i],sizes[1][j]],target,...e});
      }
    }
  }
  const starts=rows.filter(r=>r.mode==='natural').length/4;
  if(!rotation)assert.equal(starts,160);
  console.log(rises,window);
  const summary=[];
  for(const mode of modes)for(const a of sites)for(const b of sites){
    const sample=rows.filter(r=>r.mode===mode&&r.a===a&&r.b===b);
    const ratios=Object.fromEntries(endpoints.map(key=>[key,[0,1].map(k=>{
      const valid=sample.filter(r=>r[key].solo[k]>0);
      const values=valid.map(r=>r[key].paired[k]/r[key].solo[k]);
      return {mean:values.length?mean(values):null,belowOne:values.filter(v=>v<1).length,
        zeroSolo:sample.length-values.length};
    })]));
    summary.push({mode,a,b,n:sample.length,ratios});
    console.log(rotation,mode,a,b,...endpoints.flatMap(key=>ratios[key].map(r=>r.mean?.toFixed(5))));
  }
  console.log(starts,zeros.length,checks);
  return {rotation,rises,window,starts,zeros,checks,summary,rows};
}

const results=[0,.19,-.43,.61].map(study);
sea.close();
assert.equal(JSON.stringify(nodes),saved);
writeFileSync('kraken/results/tip-match.json',JSON.stringify(results)+'\n');
