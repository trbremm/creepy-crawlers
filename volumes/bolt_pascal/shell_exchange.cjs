'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const path=require.resolve('./approach_cap.cjs');
const source=fs.readFileSync(path,'utf8').split('const rows=[];')[0];
const play=new Function('require',source+'\nreturn play;')(require);
const {RollingBall,floors}=require('./snapshot/docs/bolt/twin.js');
const native=RollingBall.prototype.step;
const old=require('./results/approach_cap.json');
const project=(v,h)=>1000*(v[0]*Math.cos(h)+v[1]*Math.sin(h));
const body=s=>Object.assign(new RollingBall(),structuredClone(s));
function trace(opts,gap,phase,policy,kind='true'){
 const states=[];
 RollingBall.prototype.step=function(l,r){
   native.call(this,l,r);
   states.push(structuredClone(this));
 };
 let run;
 try{run=play(opts,{gap,phase,kind},policy);}finally{RollingBall.prototype.step=native;}
 return {states,run};
}
function coast(s,wheels){
 const b=body(s);
 for(const w of wheels)native.call(b,...w);
 assert(!b.hitWall&&Number.isFinite(b.kineticEnergy));
 return b;
}
function exchange(x,a,b){
 const t=a.run.plan.t,base=a.states[t],donor=b.states[t],angle=x.opts.angle;
 assert.deepEqual(a.run.wheels.slice(t,t+5),b.run.wheels.slice(t,t+5));
 const rows=[];
 for(const mask of [0,1,2,4,8,3,12,15]){
   const entry=body(base);
   for(const [bit,fields] of [[1,['motors']],[2,['rim']],[4,['pos','velocity']],[8,['th','yawRate']]]){
     if(mask&bit)for(const f of fields)entry[f]=structuredClone(donor[f]);
   }
   entry.motorLoad=(entry.motors[0]**2+entry.motors[1]**2)/2;
   assert(entry.motors.every(m=>Math.abs(m)<=1)&&entry.kineticEnergy>=0&&Number.isFinite(entry.slip));
   const e=coast(entry,a.run.wheels.slice(t,t+5));
   if(mask===0||mask===15)for(const f of ['motors','rim','velocity','th','yawRate','pos'])assert.deepEqual(e[f],(mask?b:a).states[t+5][f]);
   const endpoints=[a,b].map(q=>{
     const z=coast(e,q.run.wheels.slice(t+5,105+x.gap+80));
     return project([z.pos[0]-1,z.pos[1]-.9],angle);
   });
   if(mask===0||mask===15)assert(Math.abs(endpoints[mask?1:0]-1000*(mask?b:a).run.final)<1e-8);
   rows.push({mask,motors:entry.motors,rim:entry.rim,velocity:entry.velocity,th:entry.th,yawRate:entry.yawRate,
    energy:entry.kineticEnergy,slip:entry.slip,entry:project(entry.velocity,angle),release:project(e.velocity,angle),endpoints});
 }
 return rows;
}
function observe(x,q,phase){
 if(!q.run.plan)return null;
 const {t,cmd}=q.run.plan;
 const last=t-1-((t-1-phase)%5),pack=i=>({t:i,p:q.states[i].pos.map(v=>Math.round(1000*v)),h:Math.round(q.states[i].th*180/Math.PI)});
 const a=pack(last-5),b=pack(last),wheels=q.run.wheels.slice(t-10,t);
 const delivered=coast(q.states[t],Array(5).fill([cmd,cmd]));
 const drop=coast(q.states[t],Array(5).fill([0,0]));
 assert.deepEqual(delivered.velocity,q.states[t+5].velocity);
 const y=z=>-Math.sign(cmd)*project(z.velocity,b.h*Math.PI/180);
 return {t,cmd,a,b,wheels,delivered:y(delivered),drop:y(drop)};
}
function features({a,b,t,cmd,wheels}){
 const dir=-Math.sign(cmd),th=b.h*Math.PI/180;
 const progress=dir*((b.p[0]-a.p[0])*Math.cos(th)+(b.p[1]-a.p[1])*Math.sin(th))/10;
 const common=wheels.map(([l,r])=>dir*(l+r)/200),last=common.at(-1),history=common.reduce((u,v)=>u+v,0)/10;
 const speed=[1,progress,(t-b.t)/5];
 return {mean:[1],speed,last:[1,last],both:[...speed,last],history:[...speed,history]};
}
function fit(examples,key){
 const n=features(examples[0])[key].length,mat=Array.from({length:n},(_,i)=>Array.from({length:n+1},(_,j)=>i===j&&i?.01:0));
 for(const q of examples){
   const f=features(q)[key];
   for(let i=0;i<n;i++)for(let j=0;j<=n;j++)mat[i][j]+=f[i]*(j===n?q.delivered:f[j]);
 }
 for(let i=0;i<n;i++){
   const k=mat[i][i];assert(k>0);
   mat[i]=mat[i].map(v=>v/k);
   for(let j=0;j<n;j++)if(i!==j){const m=mat[j][i];mat[j]=mat[j].map((v,h)=>v-m*mat[i][h]);}
 }
 return mat.map(r=>r[n]);
}
const train=[],swaps=[];
for(const x of old){
 const [a,b]=['base','cap'].map(k=>{
   const q=trace(x.opts,x.gap,x.phase,k);
   assert.equal(q.run.final,x.cases.canonical[k].final);
   const v=observe(x,q,x.phase);if(v)train.push(v);
   return q;
 });
 if(a.run.plan&&b.run.plan&&a.run.plan.cmd===b.run.plan.cmd)
   swaps.push({world:x.opts.world,floor:x.opts.floor,forward:exchange(x,a,b),reverse:exchange(x,b,a)});
}
const weights=Object.fromEntries(Object.keys(features(train[0])).map(k=>[k,fit(train,k)]));
console.log('frozen',train.length,weights);
const exam=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.385,-.696,.732,Math.PI-.543,Math.PI+.36,Math.PI-.809].entries()){
 const opts={seed,floor,angle,world:483000+exam.length,mode:'hungry',taps:[],length:244};
 const phase=(seed*2+i)%5,gap=[45,48,49][i%3],x={opts,phase,gap,arms:{}};
 for(const k of ['base','cap']){
   const q=trace(opts,gap,phase,k),bi=trace(opts,gap,phase,k,'bi'),single=trace(opts,gap,phase,k,'single');
   assert.deepEqual(q.run.wheels,bi.run.wheels);
   assert.deepEqual(q.run.wheels.slice(0,105+gap),single.run.wheels.slice(0,105+gap));
   const readings=[];
   for(let p=0;p<5;p++){
     const v=observe(x,q,p);if(!v)continue;
     const pred=Object.fromEntries(Object.entries(features(v)).map(([key,f])=>[key,f.reduce((s,n,j)=>s+weights[key][j]*n,0)]));
     readings.push({...v,pred});
   }
   x.arms[k]={readings,final:q.run.final,bi:bi.run.final,single:single.run.approach,t50:single.run.t50};
 }
 exam.push(x);
}
fs.writeFileSync(process.argv[2],JSON.stringify({train,weights,swaps,exam}),{flag:'wx'});
