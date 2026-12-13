'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'), W=require('../docs/bolt/tapear-weights.js').hard;
const K=require('../docs/frankenbolt/listening.js'),V=require('../docs/frankenbolt/vibration.js');
const line=new K.Listener();
for(const [name,w] of Object.entries(K.words)){
  const samples=[0,4,1,2].map(i=>K.example(w).filter((_,j)=>j!==i));
  assert(line.teach(name,K.assemble(samples)[0]));
}
function listen(rows,taps){
  const {p,pulses}=ear.listen(W,rows);
  const hard=pulses.map(t=>t*1000),base=line.hear(hard).answer;
  const peak=K.strongest(line.probe(hard,rows.map(r=>r.t*1000)),p);
  const events=[...pulses];
  let hits=0;
  for(const t of taps){
    const j=events.findIndex(s=>s>=t&&s-t<=.18);
    if(j>=0){hits++;events.splice(j,1);}
  }
  return {hits,extra:events.length,base,weak:peak?.answer,score:peak?.score};
}
function assess(rows,zero,taps,w){
  const x=V.centre(rows),silent=V.centre(zero);
  const signal=x.map((v,i)=>V.sub(v,silent[i]));
  let tail=0,isolated=0,n=0;
  for(let i=0;i<rows.length;i++){
    const t=rows[i].true_t,lag=t-taps.findLast(a=>a<=t);
    if(!(lag>=.12&&lag<.6))continue;
    n++;
    tail+=V.energy(V.sub(x[i],V.predict(x,i,w)));
    isolated+=V.energy(V.sub(signal[i],V.predict(signal,i,w)));
  }
  return {tail,isolated,n,...listen(w.length?V.filter(rows,w):rows,taps)};
}
function stats(data,mode,thr=.2){
  let right=0,wrong=0,blank=0,hits=0,extra=0,tail=0,isolated=0,n=0;
  const read=r=>r.base||(r.score>thr?r.weak:null);
  for(const f of data){
    const [a,b]=f[mode];
    const y=read(a);
    if(y===f.name)right++;
    else if(y)wrong++;
    if(read(b))blank++;
    hits+=a.hits;extra+=a.extra;tail+=a.tail;isolated+=a.isolated;n+=a.n;
  }
  return {thr,right,wrong,blank,hits,extra,mse:tail/n,isolated:isolated/n,n};
}
const result={};
for(const d of [.25,1]){
  const fit=V.fit(Array.from({length:80},(_,i)=>V.centre(ear.record('single',d,510001+i).rows)));
  const models={raw:[],fixed:[1.2,-.5],fit,late:[0,...fit]},data=[];
  for(const batch of [17041,18427,19913]){
    let j=0;
    for(const [name,w] of Object.entries(K.words))for(let loss=0;loss<5;loss++)
      for(let target=0;target<5;target++)if(target!==loss){
        const seed=batch*1000+j++,rng=ear.rng(seed+998000);
        const full=K.example(w,50,rng),start=rng.uniform(1.13,1.34);
        const taps=full.map(t=>start+t/1000);
        const record=g=>ear.record('phrase',d,seed,null,taps,g);
        const zero=record(taps.map(()=>0)).rows;
        const pair=[true,false].map(on=>record(taps.map((_,i)=>Number(i!==loss&&(on||i!==target)))));
        const f={seed,batch,name,loss,target};
        for(const [mode,weights] of Object.entries(models))
          f[mode]=pair.map(r=>assess(r.rows,zero,r.taps,weights));
        data.push(f);
      }
    console.log(d,batch);
  }
  const scores={},matched={},byBatch={};
  const modes=Object.keys(models);
  for(const mode of modes){
    scores[mode]=stats(data,mode);
    byBatch[mode]=[17041,18427,19913].map(b=>stats(data.filter(f=>f.batch===b),mode));
  }
  // Match the smallest default number of correct commands if reachable.
  const goal=Math.min(...modes.map(m=>scores[m].right));
  for(const mode of modes){
    const thresholds=[.2,...data.map(f=>f[mode][0].score).filter(v=>v>.2).sort((a,b)=>a-b)];
    matched[mode]=thresholds.map(t=>stats(data,mode,t)).find(r=>r.right===goal)??null;
  }
  console.table(scores);console.table(matched);
  result[d]={models,scores,matched,byBatch,data};
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result),{flag:'wx'});
