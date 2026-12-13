'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const path=require.resolve('./approach_cap.cjs');
const source=fs.readFileSync(path,'utf8').split('const rows=[];')[0]
 .replace('const scaleTrace=[];','const scaleTrace=[];let obs,post,releaseSpeed;const late=scenario.late;')
 .replace('plan={t:Math.max(release,t+1)', 'obs={t,a:packets.at(-2),b:packets.at(-1),issued:wheels.slice(-10)};plan={t:Math.max(release,t+1)')
 .replace('if(plan&&t===plan.t){','if(plan&&(t===plan.t||t===plan.t+5)){')
 .replace('held=[plan.cmd,plan.cmd];','held=Array(2).fill((t===plan.t)!==late?plan.cmd:0);')
 .replace('wheels.push(out.wheels);',`
    if(plan&&t===plan.t+10){
       post={t,a:packets.at(-2),b:packets.at(-1)};
       const h=obs.b.h*Math.PI/180;
       releaseSpeed=-Math.sign(plan.cmd)*1000*(packet.pose.velocity[0]*Math.cos(h)+packet.pose.velocity[1]*Math.sin(h));
    }
    wheels.push(out.wheels);`)
 .replace('return {scaleTrace,','return {obs,post,releaseSpeed,scaleTrace,');
const play=new Function('require',source+'\nreturn play;')(require);
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
function speed({a,b},cmd,h=b.h){
 const th=h*Math.PI/180;
 return -Math.sign(cmd)*10*((b.p[0]-a.p[0])*Math.cos(th)+(b.p[1]-a.p[1])*Math.sin(th));
}
function features({obs,cmd}){
 const {t,a,b,issued}=obs;
 assert(t>b.t&&b.t-a.t===5&&issued.length===10);
 const u=issued.map(([l,r])=>-Math.sign(cmd)*(l+r)/200);
 const previous=mean(u.slice(0,5)),recent=mean(u.slice(5));
 const motion=[1,speed(obs,cmd)/100,(t-b.t)/5],avg=mean(u),last=u.slice().reverse().find(x=>x!==0)||0;
 return {constant:[1],motion,last:[1,last],avg:[1,avg],motionLast:[...motion,last],history:[...motion,avg],change:[...motion,recent-previous],both:[...motion,avg,recent-previous]};
}
function example(x,k,exam){
 const {opts,phase,gap}=x;
 const run=(kind,late)=>play(opts,{gap,phase,kind,late},k);
 const a=run('true',false),b=run('true',true);
 const row={world:opts.world,seed:opts.seed,floor:opts.floor,policy:k,phase,gap,base:1000*a.final};
 if(exam){
   const single=run('single',false),positive=run('positive',false);
   assert.deepEqual(single.wheels.slice(0,105+gap),a.wheels.slice(0,105+gap));
   assert(!single.plan&&!positive.plan);
   row.control={single:single.approach,t50:single.t50,positive:positive.final};
   for(const [late,q] of [[false,a],[true,b]]){
     const bi=run('bi',late);
     assert.deepEqual(q.wheels,bi.wheels);
     assert.equal(q.final,bi.final);
   }
 }
 if(!a.plan){assert.deepEqual(a.wheels,b.wheels);return row;}
 const t=a.plan.t;
 assert.deepEqual(a.obs,b.obs);
 assert.deepEqual(a.wheels.slice(0,t),b.wheels.slice(0,t));
 assert.equal(a.obs.t,t-1);
 assert.deepEqual(a.obs.issued,a.wheels.slice(t-11,t-1));
 assert.equal(a.plan.cmd,b.plan.cmd);
 for(const q of [a,b]){
   assert.equal(q.locks.at(-1).t,t+10);
   assert.equal(q.wheels.slice(t,t+10).flat().reduce((s,n)=>s+n*n,0),100000);
 }
 row.obs=a.obs;row.cmd=a.plan.cmd;
 row.arms=[a,b].map(q=>({v:q.releaseSpeed,x:1000*q.final,post:q.post,observed:speed(q.post,row.cmd,row.obs.b.h)}));
 return row;
}
const old=require('./results/approach_cap.json');
const train=old.flatMap(x=>['base','cap'].map(k=>example(x,k,false))).filter(x=>x.obs);
const impl=fs.readFileSync(require.resolve('./shell_exchange.cjs'),'utf8').split('function fit(')[1].split('const train=[];')[0];
const fit=new Function('features','assert','return function fit('+impl)(features,assert);
const keys=Object.keys(features(train[0]));
const weights=Object.fromEntries(keys.map(k=>[k,[0,1].map(i=>Object.fromEntries(['v','x'].map(y=>[y,fit(train.map(q=>({...q,delivered:q.arms[i][y]})),k)])))]));
console.log('fit frozen',train.length);
const exam=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.367,-.527,.681,Math.PI-.409,Math.PI+.592,Math.PI-.764].entries()){
 const opts={seed,floor,angle,world:520100+exam.length/2,mode:'hungry',taps:[],length:244};
 const phase=(seed*2+i)%5,gap=[45,48,49][i%3];
 for(const k of ['base','cap']){
   const q=example({opts,phase,gap},k,true);
   if(q.obs){
     const f=features(q);
     q.pred=Object.fromEntries(keys.map(key=>[key,weights[key].map(model=>Object.fromEntries(['v','x'].map(y=>[y,model[y].reduce((s,w,j)=>s+w*f[key][j],0)])))]));
   }
   exam.push(q);
 }
 if(exam.length%12===0)console.log(exam.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify({train,weights,exam}),{flag:'wx'});
