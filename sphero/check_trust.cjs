'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const V=require('../docs/frankenbolt/vibration'),L=require('../docs/frankenbolt/trust');
const {rng}=require('../docs/bolt/tapear');
const sum=a=>a.reduce((s,v)=>s+v,0),mean=a=>sum(a)/a.length;
const ratio=(x,p,i,n=35)=>{
  let raw=0,error=0;
  for(let k=i+1;k<=i+n;k++){
    raw+=V.energy(x[k]);error+=V.energy(V.sub(x[k],p[k]));
  }
  return error/(raw+1e-12);
};
const methods={trusted:{},uniform:{uniform:true},fixed:{freeze:4},straight:{feedback:0},late:{late:true},ar4:null};
function table(seed,change=true,strength=1,second=0,repeat=false){
  const R=rng(seed),a=R.uniform(5.5,9),b=R.uniform(12,19),tau=R.uniform(.14,.20);
  const x=Array.from({length:13*60},()=>[R.normal(0,.01),R.normal(0,.01),R.normal(0,.01)]);
  const onsets=[];
  for(let i=0;i<12;i++){
    const start=60+i*60+Math.floor(R.uniform(0,6));
    onsets.push(start);
    const amp=R.uniform(.8,1.2)*(i===4?strength:1);
    const f=change&&i>=4&&i<8?b:a;
    const axis=[R.uniform(-.3,.3),R.uniform(-.3,.3),1];
    const hit=(t,g)=>{
      for(let j=t;j<x.length;j++){
        const s=(j-t)/60;
        const v=amp*g*Math.exp(-s/tau)*Math.cos(2*Math.PI*f*s);
        x[j]=x[j].map((z,k)=>z+v*axis[k]);
      }
    };
    hit(start,1);
    if(second&&(i===4||(i===5&&repeat)))hit(start+Math.round(second*60/a),.75);
  }
  return {x,onsets,a,b};
}
function assess(world,mode){
  const {x,onsets}=world;
  const w=mode==='ar4'?V.fit([x.slice(0,300)]):null;
  const run=w?{pred:x.map((_,i)=>V.predict(x,i,w)),events:[],rings:[]}:
    L.run(x,x.slice(0,60),methods[mode]);
  const {pred,events,rings}=run;
  const tail=onsets.map(i=>ratio(x,pred,i));
  const early=onsets.map(i=>ratio(x,pred,i,12));
  const retention=onsets.slice(4).map(i=>Math.sqrt(V.energy(V.sub(x[i],pred[i]))/V.energy(x[i])));
  return {tail,early,retention,alarm:early[4]-mean(early.slice(1,4)),rings,
    grows:events.filter(e=>e.grew).map(e=>[e.start,e.grew]),weights:events.map(e=>e.after),
    detected:events.filter(e=>onsets.includes(e.start)).length,extra:events.filter(e=>!onsets.includes(e.start)).length};
}
module.exports={table,assess,mean};
if(require.main===module){
const batches=[21211,22541,23743],names=Object.keys(methods);
const tests={same:[false],shift:[true],soft:[false,.5],loud:[false,2],crest:[false,1,1],trough:[false,1,.5],shiftCrest:[true,1,1],shiftTrough:[true,1,.5]};
const report={};
for(const m of names){
  const cal=Array.from({length:60},(_,i)=>assess(table(900000+i,false),m).alarm).sort((a,b)=>a-b);
  report[m]={threshold:cal[56],batches:[]};
}
for(const batch of batches){
  const rows=Array.from({length:40},(_,i)=>table(batch*100+i));
  for(const m of names){
    const res=rows.map(t=>assess(t,m));
    const a=fn=>mean(res.map(fn));
    const alarms={};
    for(const [name,args] of Object.entries(tests)){
      if(!['trusted','ar4'].includes(m)&&!['same','shift'].includes(name))continue;
      let hits=0;
      for(let i=0;i<40;i++){
        const t=table(batch*100+i,...args);
        const r=name==='shift'?res[i]:assess(t,m);
        if(r.alarm>report[m].threshold)hits++;
      }
      alarms[name]=hits;
    }
    const row={batch,alarms,tail:Array.from({length:8},(_,i)=>a(r=>r.tail[i+4])),
      retention:a(r=>mean(r.retention)),min:Math.min(...res.flatMap(r=>r.retention)),
      count:a(r=>r.rings.length),sites:a(r=>sum(r.rings.map(q=>q.d))),
      multi:res.filter(r=>new Set(r.rings.map(q=>q.d)).size>1).length,
      events:a(r=>r.detected),extra:a(r=>r.extra)};
    report[m].batches.push(row);
    if(batch===batches[0])report[m].example=res[0];
  }
}
for(const [m,r] of Object.entries(report)){
  const avg=fn=>mean(r.batches.map(fn));
  console.log(m,'tail remaining %',Array.from({length:8},(_,i)=>Math.round(100*avg(b=>b.tail[i]))).join(' '),
    'alarms',Object.fromEntries(Object.keys(r.batches[0].alarms).map(k=>[k,sum(r.batches.map(b=>b.alarms[k]))])),
    'peak',avg(b=>b.retention),'loops',avg(b=>b.count),'multi',sum(r.batches.map(b=>b.multi)));
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
}
