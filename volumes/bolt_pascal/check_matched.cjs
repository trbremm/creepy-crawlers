'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {cut,rows}=require('./results/matched.json');
const cases=rows.flatMap(({opts,cmd,cases})=>{
 if(cmd)assert.equal(new Set(cases.map(q=>[q.end,q.dir,q.width,q.fault].join('/'))).size,18);
 return cases.map(q=>{
   assert.equal(q.read,Math.sign(cmd)*q.packets[10].a[0]);
   assert.equal(q.initial,q.packets[5].x-q.packets[0].x);
   assert.equal(q.current,q.packets[10].x-q.packets[5].x);
   assert.equal(q.actions.acc,q.read<=cut);
   assert.equal(q.actions.guarded,q.actions.acc||(q.read<=.05&&-Math.sign(cmd)*q.current>=8&&q.delta>=-2));
   return {...q,world:opts.world,cluster:[opts.seed,opts.floor,opts.angle].join('/'),push:[q.end,q.width,q.dir].join('/'),
      early:1000*Math.sign(cmd)*(q.take[1]-q.take[0]),final:1000*(q.zero-q.half)};
 });
});
const above=cases.filter(q=>!q.actions.acc);
const bins={all:[],sameDelivery:[],samePush:[],both:[]};
for(let i=0;i<above.length;i++)for(const y of above.slice(i+1)){
 const x=above[i];
 if(x.initial!==y.initial||x.current!==y.current||x.cluster!==y.cluster)continue;
 assert.notEqual(x.read,y.read);
 const pair=x.read<y.read?[x,y]:[y,x];
 if(x.world===y.world){
  bins.all.push(pair);
  if(x.fault===y.fault)bins.sameDelivery.push(pair);
  if(x.push===y.push)bins.samePush.push(pair);
 }else if(x.push===y.push&&x.fault===y.fault)bins.both.push(pair);
}
const countSet=(a,k)=>new Set(a.map(x=>x[k])).size;
function check(a){
 const out={pairs:a.length,worlds:countSet(a.flat(),'world'),clusters:countSet(a.flat(),'cluster')};
 for(const k of ['early','final']){
  const d=a.map(([x,y])=>x[k]-y[k]);
  out[k]={win:d.filter(x=>x>1e-9).length,tie:d.filter(x=>Math.abs(x)<=1e-9).length,lose:d.filter(x=>x< -1e-9).length,
    mean:d.length?d.reduce((x,y)=>x+y,0)/d.length:null};
 }
 return out;
}
function scores(a){
 const data={};
 for(const key of ['never','always','acc','relaxed','guarded']){
  const sum=f=>a.reduce((z,q)=>z+Number(f(q)),0);
  const act=q=>q.actions[key],endpoint=q=>act(q)?q.half:q.zero;
  data[key]={n:a.length,returns:sum(q=>endpoint(q)<0),rescues:sum(q=>q.zero>=0&&endpoint(q)<0),
    losses:sum(q=>q.zero<0&&endpoint(q)>=0),lostVsAcc:sum(q=>(q.actions.acc?q.half:q.zero)<0&&endpoint(q)>=0),
    retries:sum(q=>!!q.slot.sent&&act(q)),wrong:sum(q=>act(q)?q.slot.wrong:0),
    effort:sum(q=>act(q)?q.slot.effort:0),early:sum(q=>act(q)?q.early:0)/a.length,final:sum(q=>act(q)?q.final:0)/a.length};
 }
 return data;
}
const out={eligible:countSet(cases,'world'),clusters:countSet(cases,'cluster'),beyond:above.length,
   matches:Object.fromEntries(Object.entries(bins).map(([k,v])=>[k,check(v)])),
   scores:scores(cases),restricted:scores(above),drop:scores(cases.filter(q=>q.fault==='drop')),lost:scores(cases.filter(q=>q.fault==='lost'))};
console.log(out.eligible,out.clusters,out.beyond);console.log(JSON.stringify(out.matches));console.table(out.scores);console.table(out.restricted);
fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2),{flag:'wx'});
