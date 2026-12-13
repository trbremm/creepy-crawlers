'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {rows,cuts}=require('./results/timing.json');
const a=rows.filter(r=>r.cmd);
let seed=19910817;
const order=Array.from({length:18},(_,i)=>i);
for(let i=17;i;i--){
 seed=(Math.imul(seed,1664525)+1013904223)>>>0;
 const j=Math.floor((seed/2**32)*(i+1));
 [order[i],order[j]]=[order[j],order[i]];
}
const configs=r=>[r.opts.seed,r.opts.floor,r.opts.angle].join('/');
const names=['early','current','mean'];
function score(r,key,capped){
 const n=capped?18:1,records=[];
 for(let k=0;k<n;k++){
   let left=6;
   for(let j=0;j<18;j++){
     const q=r.cases[order[(j+k)%18]],v=q.packets[9].a[0]*Math.sign(q.cmd),w=q.packets[10].a[0]*Math.sign(q.cmd);
     assert.deepEqual(q.decisions,[v<=cuts[0],w<=cuts[1],(v+w)/2<=cuts[2]]);
     const want=q.decisions[key];
     const act=capped?left>0&&(want||left===18-j):want;
     if(act)left--;
     const final=act?q.half:q.zero;
     assert.equal(Math.abs(q.slot.sent),50);
     records.push({act:+act,forced:+(act&&!want),blocked:+(!act&&want),ok:+(final<0),
       rescue:+(q.zero>=0&&final<0),loss:+(q.zero<0&&final>=0),wrong:act?q.slot.wrong:0,
       mm:(q.zero-final)*1000,win80:+(q.end===4&&q.zero>=0&&final<0),win100:+(q.end===5&&q.zero>=0&&final<0),
       winQuiet:+(q.end===0&&q.zero>=0&&final<0)});
   }
   if(capped)assert.equal(left,0);
 }
 return Object.fromEntries(Object.keys(records[0]).map(h=>[h,records.reduce((z,q)=>z+q[h],0)/n]));
}
const report={order,cuts,eligible:a.length,configs:[...new Set(a.map(configs))],base:a.flatMap(r=>r.cases).filter(q=>q.zero<0).length};
for(const capped of [false,true]){
 const cases=a.map(r=>({start:r.opts.world,config:configs(r),policies:Object.fromEntries(names.map((name,k)=>[name,score(r,k,capped)]))}));
 const group=(s,name)=>Object.fromEntries(Object.keys(s[0].policies[name]).map(h=>[h,s.reduce((z,r)=>z+r.policies[name][h],0)]));
 const total=Object.fromEntries(names.map(k=>[k,group(cases,k)]));
 const byConfig=report.configs.map(c=>Object.fromEntries(names.map(k=>[k,group(cases.filter(r=>r.config===c),k)])));
 const compare=(s,k)=>[-1,0,1].map(i=>s.filter(g=>Math.sign(Math.round(18*(g.mean.ok-g[k].ok)))===i).length);
 const pairs=names.slice(0,2).map(k=>({k,start:compare(cases.map(r=>r.policies),k),config:compare(byConfig,k)}));
 report[capped?'budget':'natural']={cases,total,byConfig,pairs};
 console.log(capped,JSON.stringify(total),JSON.stringify(pairs));
}
console.log(report.eligible,report.configs.length,report.base);
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
