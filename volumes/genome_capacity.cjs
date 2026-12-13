/* node volumes/genome_capacity.cjs new-freeze.json
   Reuse #66's body. This file never creates a destination. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {live,mutate}=require('./genome_buds.cjs');
const {random,worlds}=require('./genome_foragers.cjs');
const {cos,sin,hypot}=Math;
const offsets=[5,10,15,20];
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
const dist=(a,b)=>hypot(a[0]-b[0],a[1]-b[1]);
function episode(g,w,offset,start=0,draw=false,mode='live'){
  const trial={start,onset:start+offset};
  if(draw)trial.path=[[0,0]];
  live(g,w,mode,null,null,26,null,trial);
  const a=trial.origin,b=trial.end;
  function local(x,y){
    return [(x-a.x)*cos(a.h)+(y-a.y)*sin(a.h),(y-a.y)*cos(a.h)-(x-a.x)*sin(a.h)];
  }
  const out={p:local(b.x,b.y),food:b.food-a.food,connected:trial.connected,origin:a};
  if(draw) out.path=trial.path.map(([x,y],i)=>i?local(x,y):[0,0]);
  return out;
}
function repertoire(rows){
  const centres=offsets.map((_,i)=>[0,1].map(k=>mean(rows.map(r=>r[i].p[k]))));
  const scatter=mean(centres.map((p,i)=>Math.sqrt(mean(rows.map(r=>dist(r[i].p,p)**2)))));
  const gaps=centres.flatMap((p,i)=>centres.slice(i+1).map(q=>dist(p,q)));
  const gap=Math.min(...gaps);
  return {centres,gap,scatter,score:gap-scatter};
}
function rank(pop,ws,job){
  return pop.map(({id,g})=>{
    const rows=ws.map(w=>offsets.map(t=>episode(g,w,t)));
    const food=rows.flat().reduce((s,c)=>s+c.food,0);
    const rep=repertoire(rows);
    return {id,g,food,rep,fitness:job==='food'?food:rep.score};
  }).sort((a,b)=>b.fitness-a.fitness);
}
function evolve(seed,job){
  const r=random(seed);
  const founders=Array.from({length:48},(_,id)=>({id,g:mutate(r)}));
  let pop=founders;
  const curve=[];
  for(let gen=0;gen<40;gen++){
    const ranked=rank(pop,worlds(6800000+seed*100+gen,4),job);
    curve.push([ranked[0].fitness,mean(ranked.map(p=>p.fitness))]);
    if(gen===39){pop=ranked;break}
    pop=Array.from({length:48},(_,i)=>{
      if(i<4)return ranked[i];
      const p=ranked[Math.floor(8*r())];
      return {id:p.id,g:mutate(r,p.g)};
    });
  }
  const best=rank(pop.slice(0,8),worlds(6810000+seed,32),job)[0];
  return {seed,job,best,ancestor:founders[best.id],curve,rngCheck:r()};
}
if(require.main===module){
  const records=[];
  for(const seed of [11,29,47]){
    const pair=['food','capacity'].map(job=>evolve(seed,job));
    assert.equal(pair[0].rngCheck,pair[1].rngCheck);
    for(const l of pair) console.log(seed,l.job,l.best.id,l.best.food,l.best.rep);
    records.push(...pair);
  }
  fs.writeFileSync(process.argv[2],JSON.stringify({offsets,records},null,2)+'\n',{flag:'wx'});
}
module.exports={offsets,episode,repertoire,mean,dist};
