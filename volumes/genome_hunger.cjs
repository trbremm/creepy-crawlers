/* node volumes/genome_hunger.cjs new-freeze.json
   Only the second genome is varied. No lookup of the best latency during training. */
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {random,worlds}=require('./genome_foragers.cjs');
const {mutate,cell,bud,live}=require('./genome_buds.cjs');
const raw=fs.readFileSync(__dirname+'/results/genome_capacity.json');
const digest=crypto.createHash('sha256').update(raw).digest('hex');
assert.equal(digest,'2c9e7dcc0b4aa94b3f2aed62e67792dd1af5814f2ef79a95bddfd4583bcb9eae');
const motor=Object.freeze(JSON.parse(raw).records.find(l=>l.job==='capacity'&&l.seed===47).best.g);
const {abs,cos,tanh,min,max}=Math;
const price=.02;

function vary(r,parent){
  const g=mutate(r,parent);
  for(const [k,limit] of Object.entries({need:1.5,receptor:3,tonic:1,threshold:1.4})){
    g[k]=!parent||r()<.015 ? (2*r()-1)*limit :
      min(limit,max(-limit,parent[k]+(r()<.32?(r()+r()-1)*limit*.3:0)));
  }
  return g;
}

// The chooser has its own reserve and clockless, one-bit readout.
// Its rotation, resource bids, local reproduction and wiring reuse the bud model.
function makeChooser(g,hungry,mode='live',record=null){
  let cells=[cell(g,0,-1,0,0,g.heading,g.phase,1.8)],bank=26,nextId=1;
  return (sample,empty)=>{
    const need=Number(hungry && empty);
    let total=0,out=-Infinity;
    for(const c of cells){
      c.scent=mode==='center'?sample(0,0):sample(c.x,mode==='mirror'?-c.y:c.y);
      c.claim=c.bid*(.12+c.scent);total+=c.claim;
      let incoming=0;
      if(mode!=='mute')for(const src of c.incoming) incoming+=src.signal;
      incoming/=max(1,c.incoming.length);
      const drive=g.gain*incoming+g.need*need;
      c.next=c.send*tanh(g.receptor*c.scent+g.tonic+drive);
      if(c.id===0)out=g.self*c.scent+drive-g.threshold;
    }
    if(record)record.push({need,out,count:cells.length,inputs:cells[0]?.incoming.length??0,
      cells:cells.map(c=>[c.id,c.x,c.y,c.scent,c.signal,c.e])});
    if(out>0)return true;
    const supply=total?min(bank,.54):0;bank-=supply;
    let deaths=0;
    for(const c of cells){
      c.signal=c.next;c.age++;c.dir+=g.spin*c.scent;
      c.e+=supply*c.claim/total;
      c.e-=.052+.006*g.step+.003*c.incoming.length+.02*abs(g.spin*c.scent);
      if(c.e<=0)deaths++;
    }
    if(deaths){
      cells=cells.filter(c=>c.e>0);
      for(const c of cells)c.incoming=c.incoming.filter(src=>src.e>0);
    }
    const before=cells.length;
    for(let i=0;i<before;i++){
      const c=cells[i];
      if(c.e>=g.divide && bud(g,c,cells,nextId))nextId++;
    }
    return false;
  };
}
function run(g,w,hungry,mode='live',trace=null,record=null){
  const trial={start:0,onset:Infinity,chooser:makeChooser(g,hungry,mode,record)};
  const food=live(motor,w,'live',null,trace,26,null,trial);
  return {food,t:trial.onset===Infinity?null:trial.onset};
}
function evaluate(g,ws){
  let hit=0,hungry=0,fed=0;
  for(const w of ws){
    const a=run(g,w,true), b=run(g,w,false);
    hit+=Number(a.food>0);
    hungry+=Number(a.t!==null);fed+=Number(b.t!==null);
  }
  return {hit,hungry,fed,fitness:hit-price*(hungry+fed)};
}
function rank(pop,ws){
  return pop.map(({id,g})=>({id,g,...evaluate(g,ws)})).sort((a,b)=>b.fitness-a.fitness);
}
function evolve(seed){
  const r=random(seed),founders=Array.from({length:48},(_,id)=>({id,g:vary(r)}));
  let pop=founders;
  const curve=[];
  for(let gen=0;gen<50;gen++){
    const ranked=rank(pop,worlds(6900000+seed*100+gen,40));
    curve.push([ranked[0].hit,ranked[0].hungry,ranked[0].fed]);
    if(gen===49){pop=ranked;break}
    pop=Array.from({length:48},(_,i)=>{
      if(i<4)return ranked[i];
      const p=ranked[Math.floor(8*r())];
      return {id:p.id,g:vary(r,p.g)};
    });
  }
  const qualifier=worlds(6910000+seed,128);
  const best=rank(pop.slice(0,8),qualifier)[0];
  console.log(seed,best.hit,best.hungry,best.fed,best.fitness);
  return {seed,best,ancestor:founders[best.id],curve};
}
if(require.main===module){
  const lines=[11,29,47].map(evolve);
  fs.writeFileSync(process.argv[2],JSON.stringify({digest,price,lines},null,2)+'\n',{flag:'wx'});
}
module.exports={run,makeChooser,motor,digest,price};
