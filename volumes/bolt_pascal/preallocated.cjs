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

function reader([before,cue,now],delay,mode,shelf){
 const pose=estimate(cue,now);
 const vec=subtract(aligned(cue),aligned(before));
 const displacement=vec.map(v=>-.25*v/Math.hypot(...vec));
 const goal=pose.pos.map((v,i)=>v+displacement[i]);
 const end=displacement[0]*Math.cos(pose.th)+displacement[1]*Math.sin(pose.th)<0?-1:1;
 
 let pair;
 for(let j=0;j<=(mode==='one'?0:delay/20);j++){
   const dt=mode==='linear'?j*.02:0;
   pair=ask(shelf,{...pose,pos:pose.pos.map((v,i)=>v+dt*pose.velocity[i]),th:pose.th+dt*pose.yawRate},goal,end,0);
 }
 return pair;
}


const rows=require('./results/settle.json');
const samples=[];
for(const r of rows.filter(x=>x.fresh))for(const c of r.cases)for(const mode of ['one','repeat','linear']){
 const before=performance.now();
 const s=new ShelfController();
 const t=performance.now();
 const w=reader(c.packets,c.delay,mode,s);
 const elapsed=performance.now()-t;
 assert.deepEqual(w,c.choices[mode].w);
 samples.push({world:r.opts.world,delay:c.delay,drop:c.drop,mode,init:t-before,elapsed});
}
for(const mode of ['one','repeat','linear']){
 const a=samples.filter(q=>q.mode===mode);
 const elapsed=a.map(q=>q.elapsed).sort((a,b)=>a-b);
 console.log(mode,elapsed[60],elapsed.at(-1),a.filter(q=>q.elapsed>(q.delay===40?5:10)).length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(samples),{flag:'wx'});
