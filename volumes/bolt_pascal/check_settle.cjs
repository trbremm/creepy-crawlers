'use strict';const fs=require('node:fs'),assert=require('node:assert/strict');
const {ShelfController}=require('./snapshot/docs/bolt/twin.js');
const {orient}=require('./snapshot/docs/bolt/echo-pilot.js');
const quant=(x,n)=>Math.round(n*x)/n;
function sense(p){
 return {pos:p.pose.pos.map(v=>quant(v,1000)),th:quant(p.pose.th,180/Math.PI),acc:p.acc.slice(),time:p.tick*20};
}
const subtract=(a,b)=>a.map((v,i)=>v-b[i]);
function estimate(a,b){
 return {pos:b.pos,th:b.th,velocity:subtract(b.pos,a.pos).map(x=>10*x),yawRate:10*Math.atan2(Math.sin(b.th-a.th),Math.cos(b.th-a.th))};
}
function ask(shelf,pose,goal,end,rest){
 const th=pose.th+(end===1?0:Math.PI);
 const [l,r]=shelf.step({...pose,th},goal);
 const [x,y]=subtract(goal,pose.pos);
 const f=Math.max(0,(Math.cos(th)*x+Math.sin(th)*y)/Math.max(.001,Math.hypot(x,y)));
 const turn=(l-r)/2,drive=.65*(l+r)/2*f;
 return orient([drive+turn,drive-turn],end).map(v=>Math.round(v*(1-rest)));
}
function aligned({acc:[x,y],th}){
 return [Math.cos(th)*x-Math.sin(th)*y,Math.sin(th)*x+Math.cos(th)*y];
}

function reader([before,cue,now],delay,mode){
 const pose=estimate(cue,now);
 const vec=subtract(aligned(cue),aligned(before));
 const displacement=vec.map(v=>-.25*v/Math.hypot(...vec));
 const goal=pose.pos.map((v,i)=>v+displacement[i]);
 const end=displacement[0]*Math.cos(pose.th)+displacement[1]*Math.sin(pose.th)<0?-1:1;
 const shelf=new ShelfController();
 let pair;
 for(let j=0;j<=(mode==='one'?0:delay/20);j++){
   const dt=mode==='linear'?j*.02:0;
   pair=ask(shelf,{...pose,pos:pose.pos.map((v,i)=>v+dt*pose.velocity[i]),th:pose.th+dt*pose.yawRate},goal,end,0);
 }
 return pair;
}

const rows=require('./results/settle.json'),report={};
const modes=['ideal','one','repeat','linear'];
function summarize(a,k){
 const n=f=>a.filter(f).length,mean=f=>a.reduce((z,r)=>z+f(r),0)/a.length;
 const pick=r=>r.choices[k];
 const win=r=>r.base>=0&&pick(r).final<0,lose=r=>r.base<0&&pick(r).final>=0;
 const starts=f=>new Set(a.filter(f).map(r=>r.world)).size;
 const ms=a.map(r=>pick(r).elapsed).sort((x,y)=>x-y);
 return {n:a.length,ordinary:n(r=>r.base<0),ok:n(r=>pick(r).final<0),wins:n(win),lost:n(lose),winningStarts:starts(win),losingStarts:starts(lose),
   gainMM:mean(r=>1000*(r.base-pick(r).final)),held:mean(r=>2.5*pick(r).w.reduce((s,v)=>s+v*v,0)),energy:mean(r=>pick(r).energy),ordinaryEnergy:mean(r=>r.energy),
   wheel:mean(r=>pick(r).w.reduce((s,v,i)=>s+Math.abs(v-r.choices.ideal.w[i]),0)/2),
   different:n(r=>(pick(r).final<0)!==(r.choices.ideal.final<0)),p95:ms[Math.ceil(.95*ms.length)-1],max:ms.at(-1),over:n(r=>pick(r).elapsed>(r.delay===40?5:10))};
}
for(const fresh of [false,true]){
 const a=rows.filter(r=>r.fresh===fresh).flatMap(r=>r.cases.map(q=>({...q,world:r.opts.world,base:r.base,energy:r.energy})));
 for(const r of a)for(const mode of modes.slice(1)){
   assert.deepEqual(reader(r.packets,r.delay,mode),r.choices[mode].w);
   assert.deepEqual(r.packets.map(x=>x.time),[2900,3000,3100]);
 }
 const out=report[fresh?'fresh':'prior']={};
 for(const k of modes){
   const b=out[k]={all:summarize(a,k)};
   for(const delay of [40,100])for(const drop of [false,true])
     b[delay+'_'+drop]=summarize(a.filter(r=>r.delay===delay&&r.drop===drop),k);
   console.log(fresh,k,...Object.values(b.all).map(v=>+v.toFixed(3)),Object.values(b).slice(1).map(z=>[z.ok,z.wins,z.lost]));
 }
 const example=a.find(x=>x.world===182007&&x.delay===100&&x.drop);
 if(example)console.log(example.choices);
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
