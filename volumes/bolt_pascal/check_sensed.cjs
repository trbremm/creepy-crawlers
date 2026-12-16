'use strict';
const fs=require('node:fs');
const assert=require('node:assert/strict');
const {Brake,match}=require('./sensed.cjs');
const data=JSON.parse(fs.readFileSync(process.argv[2]));
const reports={};
for(const group of new Set(data.map(x=>x.group))){
  const a=data.filter(x=>x.group===group);
  const summary=reports[group]={n:a.length};
  for(const k of ['base','ideal','cmd','acc']){
    const n=f=>a.filter(r=>f(r[k],r.base,r.opts)).length;
    const bad=m=>m.force&&(Math.abs(m.forward)<=.015||m.force*m.forward>0);
    summary[k]={correct:n(x=>x.correct),rescues:n((x,b)=>x.correct&&!b.correct),loss:n((x,b)=>b.correct&&!x.correct),
      brake:n(x=>x.first),wrongOrStoppedStart:n(x=>x.marks?.length&&bad(x.marks[0])),
      wrongOrStoppedAny:n(x=>x.marks?.some(bad)),unclean:n((x,b,o)=>String(o.taps)!==String(x.events)),
      wall:n(x=>x.wall),pre:n(x=>x.pre),unexpired:n(x=>x.expired===false)};
    if(group==='blocked')assert.equal(n(x=>x.travel!==0),0);
    if(['hungry','fed'].includes(group))for(const r of a)assert.equal(r[k].correct,r[k].final<0);
    console.log(group,k,...Object.values(summary[k]));
  }
  summary.changedComparedWithCommand=a.filter(r=>r.acc.final!==r.cmd.final).length;
  summary.example=(a.find(r=>r.acc.correct&&!r.base.correct)??a.find(r=>r.cmd.first&&!r.acc.first))?.opts;
  if(summary.example){
    const r=a.find(r=>r.opts===summary.example);
    assert.deepEqual(JSON.parse(JSON.stringify(match(r.opts,group))),r);
    console.log('replayed',r.opts,r.base.final,r.acc.final,r.acc.first,r.cmd.first);
  }
}
for(const k of ['acc','cmd']){
  const b=new Brake(k);
  for(let i=0;i<45;i++){assert.equal(b.request(i===0,false),0);b.observe(i<3?-1000:k==='acc'?.02:30);}
  for(let i=0;i<6;i++){assert.equal(b.request(i===0,true),i===5?0:-100);b.observe(-1000);}
}
fs.writeFileSync(process.argv[3],JSON.stringify(reports,null,2),{flag:'wx'});

