'use strict';
const assert=require('node:assert/strict');
const {train,reader}=require('./learn_close.cjs');
const {watch}=require('./missing_event.cjs');
const fs=require('node:fs');
const path=require('node:path');
const dir=path.join(__dirname,'results');
const seq=n=>Array.from({length:n},(_,i)=>i);
function random(seed) {
  let x=seed;
  return n=>{
    x=(Math.imul(x,1664525)+1013904223)>>>0;
    return Math.floor(n*x/4294967296);
  };
}
function shuffle(a,r) {
  for(let i=a.length-1;i>0;i--) {
    const j=r(i+1);
    [a[i],a[j]]=[a[j],a[i]];
  }
  return a;
}
function feed(port,gaps) {
  port.tick(true,true);
  for(const gap of gaps) for(let t=1;t<=gap;t++) port.tick(t===gap,true);
}
function fit(short,long) {
  const model=train();
  feed(model,[63,133,...short.flatMap((s,i)=>[s,long[i]])]);
  return model.freeze();
}
function exposure(seed,k) {
  const r=random(seed);
  const a=seq(10).flatMap(i=>[50,70,65,65,i<k?51:60,i<k?89:80]);
  for(let i=0;i<70;i++) {
    const d=1+r(14);
    a.push(65-d,65+d);
  }
  const sorted=a.slice().sort((x,y)=>x-y);
  assert.equal((sorted[99]+sorted[100])/2,65);
  assert.equal(a.reduce((x,y)=>x+y)/a.length,65);
  const short=shuffle(a,r);
  const long=shuffle(seq(200).map(i=>120+i%31),r);
  return fit(short,long);
}
function query(model,short,q=1,pool=false) {
  const port=reader(model,q,pool);
  assert.equal(port.window(),null);
  feed(port,short?[57,128,73,146]:[128,57,146,73]);
  return port.window();
}
function test(window,arrival=null,hole=null,stop=200) {
  const next=watch(window);
  let first=null,last;
  for(let t=1;t<=stop;t++) {
    last=next(t===arrival,t!==hole);
    if(last.before==='missed') first ??=t;
  }
  return {first,last};
}
function controlled(model,k,q) {
  const short=query(model,true,q),long=query(model,false,q);
  const alarm=test(short).first;
  assert.equal(alarm,k===10 || (k===1 && q===1)?90:81);
  assert.deepEqual(long,[120,150]);
  assert.equal(test(long).first,151);
  assert.deepEqual(query(model,true,q,true),query(model,false,q,true));
  for (const w of [short,long]) {
    const u=w[1];
    assert.equal(test(w,u,u).last.state,'unknown');
    assert.equal(test(w,null,u+1).first,u+1);
    const late=test(w,u+1,null,u+1).last;
    assert.equal(late.verdict,'missed');
    assert.equal(late.armed,false);
    assert.equal(late.received,u+1);
  }
  const arrivals=[80,81,84,89,90];
  return {q,short,long,alarm,pooled:query(model,true,q,true),
    alarmAt85:test(short,null,null,85).last.state,
    earlyOn:arrivals.filter(t=>test(short,t).first!==null),
    blind89:test(short,89,89).last.state};
}
function stress(model,short) {
  const w=query(model,short);
  const listen=process.argv[2]==='--listen';
  if(listen) w[0]=1;
  const [lo,hi]=short?[48,83]:[113,158];
  const early=seq(hi-lo+1).map(i=>lo+i).filter(t=>test(w,t).first!==null);
  return {window:w,first:test(w).first,offset:test(w).first-hi-1,
    ...(listen ? {blindFirst:test(w,null,1).last.state} : {}),
    early,blindEndpoints:[lo,hi].map(t=>test(w,t,t).last.state)};
}

const filename=path.join(dir,'close_counts.json');
if(process.argv[2]==='--train') {
  const models={};
  for(const seed of [31,67,109]) {
    for(const k of [0,1,10]) models[seed+'-tail-'+k]=exposure(seed,k);
    const r=random(seed+10000);
    const s=seq(256).map(()=>48+r(36)),l=seq(256).map(()=>113+r(46));
    for(const n of [32,256]) models[seed+'-random-'+n]=fit(s.slice(0,n),l.slice(0,n));
  }
  fs.writeFileSync(filename,JSON.stringify(models,null,2)+'\n');
} else {
  const models=JSON.parse(fs.readFileSync(filename,'utf8'));
  const rows={};
  for(const [name,model] of Object.entries(models)) {
    const [,kind,n]=name.split('-');
    if(process.argv[2]==='--listen' && kind==='tail') continue;
    rows[name]=kind==='tail' ? [1,.99].map(q=>controlled(model,+n,q))
                             : [true,false].map(s=>stress(model,s));
  }
  if(process.argv[2]==='--show') {
    console.table(Object.entries(rows).filter(([key])=>key.startsWith('31-tail'))
      .flatMap(([key,pair])=>pair.map(r=>({key,q:r.q,first:r.alarm,at85:r.alarmAt85,blind89:r.blind89}))));
  } else console.log(JSON.stringify(rows,null,2));
}
