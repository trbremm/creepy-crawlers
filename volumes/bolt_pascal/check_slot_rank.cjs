'use strict';
const assert=require('node:assert/strict');
const {exam,weights,train}=require('./results/slot_rank.json');
const mean=(a,f)=>+(a.reduce((s,x)=>s+f(x),0)/a.length).toFixed(3);
const count=(a,f)=>a.filter(f).length;
const idx=(q,k)=>k==='early'?0:k==='late'?1:Number(q.pred[k][1].x<q.pred[k][0].x);
const keys=Object.keys(weights);
for(const q of exam.filter(x=>x.obs)){
 assert(!train.some(y=>y.world===q.world));
 assert(q.obs.t===107+q.gap&&q.obs.b.t<q.obs.t&&q.obs.issued.length===10);
 for(const a of q.arms)assert(a.post.t===q.obs.t+11&&a.post.b.t<a.post.t);
}
for(const floor of ['all','nominal','slick']){
 const rows=exam.filter(x=>x.obs&&(floor==='all'||x.floor===floor));
 console.log(floor,rows.length,new Set(rows.map(x=>x.world)).size,'by seed',...[1,2,3].map(seed=>count(rows,x=>x.seed===seed)));
 for(const key of ['early','late',...keys]){
   const choose=q=>q.arms[idx(q,key)];
   const pair=(q,y)=>(q.pred[key][1][y]-q.pred[key][0][y])-(q.arms[1][y]-q.arms[0][y]);
   const metrics=['early','late'].includes(key)?[]:[
     mean(rows,q=>(Math.abs(q.pred[key][0].v-q.arms[0].v)+Math.abs(q.pred[key][1].v-q.arms[1].v))/2),
     mean(rows,q=>Math.abs(pair(q,'v'))),mean(rows,q=>Math.abs(pair(q,'x')))];
   console.log(key, ...metrics,'late',count(rows,q=>idx(q,key)),'correct rank',count(rows,q=>choose(q).x<=q.arms[1-idx(q,key)].x),
    'regret',mean(rows,q=>choose(q).x-Math.min(...q.arms.map(a=>a.x))),
    'wins',count(rows,q=>choose(q).x<0),count(rows,q=>choose(q).x<-5));
 }
}
for(const policy of ['base','cap']){
 const a=exam.filter(x=>x.policy===policy);
 console.log(policy,'single positive t50',count(a,x=>x.control.single>0),count(a,x=>x.control.positive>0),count(a,x=>x.control.t50!==null));
 for(const k of ['early','late','both']){
   const y=q=>q.obs?q.arms[idx(q,k)].x:q.base;
   console.log(k,count(a,x=>y(x)<0),count(a,x=>y(x)<-5));
 }
}
const all=exam.filter(q=>q.obs);
for(const i of [0,1]){
 const v=q=>q.arms[i].v;
 const start=q=>{
   const {a,b}=q.obs,h=b.h*Math.PI/180;
   return -Math.sign(q.cmd)*10*((b.p[0]-a.p[0])*Math.cos(h)+(b.p[1]-a.p[1])*Math.sin(h));
 };
 const predicted=q=>q.arms[i].observed<start(q);
 console.log('post',i,'lower than prior measurement',count(all,q=>v(q)<start(q)),'read lower',count(all,predicted),'match',count(all,q=>predicted(q)===(v(q)<start(q))),'MAE',mean(all,q=>Math.abs(v(q)-q.arms[i].observed)));
}
for(const seed of [1,2,3])console.log(seed,count(all,x=>x.seed===seed&&x.arms[0].x<x.arms[1].x),count(all,x=>x.seed===seed));
