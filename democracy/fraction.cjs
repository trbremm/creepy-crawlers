'use strict';
const {worlds}=require('../volumes/genome_foragers.cjs');
const {lines}=require('../volumes/results/genome_buds.json');
const {evaluate,summary}=require('./swim.cjs');
const revised=require('./revised.json').locus;
const zero={drive:0,neighbors:0,delay:0,price:0,shortfall:0};
const variants={revised,age:{...zero,delay:4},instant:{...revised,delay:0},first:require('./allele.json').locus};
function select(line){
  const ws=worlds(91473,48),scores=[];
  for(const fraction of [0,1/64,1/16,1/4,1/2,3/4]){
    for(const [name,locus] of Object.entries(variants)){
      const council={...locus,fraction};
      const {runs}=evaluate({...line.best.g,council},ws);
      scores.push({name,council,food:runs.reduce((s,r)=>s+r.food,0)});
      if(!fraction)break;
    }
  }
  scores.sort((a,b)=>b.food-a.food);
  return {seed:line.seed,selected:scores[0],scores};
}
function test(line){
  const {council}=require('./selected.json').find(l=>l.seed===line.seed).selected;
  const ws=worlds(91474,128,true),base=line.best.g;
  const full=evaluate({...base,council},ws);
  const output={};
  for(const [name,g] of Object.entries({full:council,original:null,
    constant:{...zero,fraction:council.fraction},reverse:council,
    delay:{...council,delay:0},neighbors:{...council,neighbors:0},drive:{...council,drive:0},
    age:{...variants.age,fraction:council.fraction}})){
    const run=name==='full'?full:evaluate({...base,council:g},ws,name==='reverse'?'reverseTies':'live');
    const diff=run.runs.map((r,i)=>full.runs[i].food-r.food);
    const pairs=diff.filter((_,i)=>!(i%2)).map((_,i)=>diff[2*i]+diff[2*i+1]);
    output[name]={...summary(run,full),pairWins:pairs.filter(x=>x>0).length,
      pairLosses:pairs.filter(x=>x<0).length};
  }
  return {seed:line.seed,output};
}
const fn={select,test}[process.argv[2]];
console.log(JSON.stringify(lines.map(fn),null,2));
