// Independent evaluator. Node and the browser import the same world and living brain.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {deepStrictEqual,ok} from 'node:assert';
import net from 'node:net';
import {syncBuiltinESMExports} from 'node:module';
import {birth,sense,field} from '../docs/frankenbolt/tissue.mjs';
import {childhood,probe,random} from '../docs/frankenbolt/habitat.mjs';
const input=JSON.parse(readFileSync(0,'utf8'));
const {boards,operation}=input;
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
let attempts=0;
const offline=()=>{attempts++;throw Error('Offline school');};
net.Socket.prototype.connect=globalThis.fetch=offline;
syncBuiltinESMExports();
const output=x=>{deepStrictEqual(attempts,0);process.stdout.write(JSON.stringify(x));};
function resume(board,s){
  const frames=[];
  for(let k=0;k<30;k++){
    const light=k>=4&&k<10?20:60;
    const velocity=[k<15?.05:0,0];
    frames.push(sense(board,s,{light,velocity,acceleration:[0,0]}));
  }
  return hash([frames,s]);
}
function replay(board,rows){
  return rows.map(({id,samples})=>{
    const s=birth(board,1);
    let last=null,used=0;
    for(const f of samples){
      if(f.light==null){last=null;continue;}
      if(last!==null&&f.t>last){
        sense(board,s,f,f.t-last,{freeze:true});
        used++;
      } else s.light=f.light;
      last=f.t;
    }
    return {id,used,final:hash(s),counterfactual_effort:s.cost};
  });
}
function score(board,seed,rest){
  const out={};
  for(const kind of ['hand','clear','slow','lamp','sham']){
    const trials=[0,1,2,3].map(room=>probe(board,seed,rest,room,kind));
    out[kind]=Object.fromEntries(['clear','metres','effort'].map(k=>[k,mean(trials.map(t=>t[k]))]));
  }
  deepStrictEqual(out.hand,out.sham);
  return out;
}
function compare(rows){
  const differences=rows.map(({paired,independent})=>paired.hand.clear-independent.hand.clear);
  const rng=random(516);
  const samples=Array.from({length:4000},()=>mean(differences.map(()=>differences[Math.floor(rng()*rows.length)]))).sort((a,b)=>a-b);
  const effect=mean(differences),ci=[samples[99],samples[3899]];
  const summary={effect,ci,threshold:effect>=.2&&ci[0]>0};
  for(const label of ['paired','independent']){
    summary[label]={};
    for(const kind of ['hand','clear','slow','lamp','sham']){
      const group=rows.map(r=>r[label][kind]);
      summary[label][kind]=Object.fromEntries(['clear','metres','effort'].map(k=>[k,mean(group.map(g=>g[k]))]));
    }
  }
  return summary;
}
function school(){
  const rows=[],summary={},cuts=[],checkpoint={};
  for(const board of boards) for(const delay of [10,5,16]){
    const tag=board.body.tag;
    const group=[];
    for(let seed=701;seed<=732;seed++){
      const row={seed,tag,delay};
      for(const paired of [true,false]){
        const {brain,doses,restrictions,shadows}=childhood(board,seed,paired,delay);
        const key=paired?'paired':'independent';
        row[key]={...score(board,seed,brain.rest),doses,restrictions,shadows,cost:brain.cost,
          retained:mean(brain.rest),saturated:brain.rest.filter(x=>x===.06).length,
          state:hash(brain),memory:hash(brain.rest)};
        if(seed===701&&delay===10) checkpoint[tag+'-'+key]=brain;
      }
      if(board===boards[0]&&delay===10){
        const blank=birth(board,seed).rest;
        const cut={seed,erased:score(board,seed,blank).hand};
        for(const name of ['freeze','modulation']){
          const s=childhood(board,seed,true,delay,{[name]:true}).brain;
          deepStrictEqual(s.rest,blank);
          cut[name]=score(board,seed,s.rest).hand;
        }
        cuts.push(cut);
      }
      group.push(row); rows.push(row);
    }
    summary[tag+'-'+delay]=compare(group);
  }
  const first=boards[0], saved=checkpoint[first.body.tag+'-paired'];
  const s=birth(first,9), clone=structuredClone(s);
  for(let i=0;i<15;i++){
    const frame={light:i<5?55:22,velocity:[0,0],acceleration:[0,0]};
    deepStrictEqual(sense(first,s,{...frame,hand:true}),sense(first,clone,{...frame,hand:false}));
  }
  ok(s.cost>0);
  const pathways={};
  for(const name of ['intact','drive','motor']){
    const state=birth(first,701);
    const action=sense(first,state,{light:60,velocity:[0,0],acceleration:[0,0]},.1,{[name]:true});
    pathways[name]={action,activity:hash(state.activity)};
  }
  ok(pathways.drive.action.speed<pathways.intact.action.speed*.1);
  deepStrictEqual(pathways.motor.activity,pathways.intact.activity);
  deepStrictEqual(pathways.motor.action.speed,0);
  return {summary,rows,cuts,checkpoint,pathways,attempts,restart:resume(first,structuredClone(saved)),
    traces:replay(first,input.traces)};
}
if(operation==='resume') output(resume(boards[0],input.saved));
else if(operation==='field'){
  let old=birth(boards[0],1).activity;
  output(input.samples.map(([a,b])=>{const r=field(boards[0].part,old,a,b);old=r.next;return r.arrow;}));
} else output(school());
