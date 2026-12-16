'use strict';
const assert=require('node:assert/strict');
const {random,worlds}=require('../volumes/genome_foragers.cjs');
const {mutate,bud,cell}=require('../volumes/genome_buds.cjs');
const {lines}=require('../volumes/results/genome_buds.json');
const {evaluate,summary}=require('./swim.cjs');
const {elect,accumulate,allocation}=require('../volumes/claims.cjs');
const locus={...require('./revised.json').locus,fraction:1/16,deficit:true};

function pair(deficit,swap,mode='live',social=false){
  const g={...lines[0].best.g,divide:2,council:{...locus,deficit,fraction:.5}};
  const cells=[0,1].map(id=>cell(g,id,-1,id*10,0,0,0,1.8));
  for(const c of cells){
    c.claim=1;
    c.incoming=[{claim:social?c.id:1}];
    c.e=social ? 1 : (c.id===Number(swap) ? .25 : 1.75);
    accumulate(g,c);
    c.e=1.8;
    accumulate(g,c);
  }
  const id=elect(g,cells,.54,mode);
  // Standard half share in this fixture suffices for exactly one birth.
  for(const c of cells)c.e+=allocation(c,id,.54,2,g.council.fraction)-.07;
  for(const c of cells.slice())if(c.e>=g.divide)assert(bud(g,c,cells,2));
  assert.equal(cells.length,3);
  assert.equal(cells[2].parent,id);
  return id;
}
const history=[true,false].map(d=>[false,true].map(s=>pair(d,s)));
const messages=['live','shiftClaims'].map(m=>pair(true,false,m,true));
assert.deepEqual(history,[[0,1],[0,0]]);
assert.deepEqual(messages,[1,0]);
function study(line){
  const ws=worlds(91475,64,true);
  const g={...line.best.g,council:locus};
  const r=random(line.seed);
  const children=Array.from({length:64},()=>mutate(r,g));
  const copies=children.filter(c=>c.council.deficit).length;
  assert(copies>0 && copies<64 && children.every(c=>c.council!==locus));
  const full=evaluate(g,ws);
  const stats={};
  for(const [name,edit] of Object.entries({full:{},clock:{deficit:false},off:{delay:0},shiftClaims:{},original:null})){
    const run=name==='full'?full:evaluate({...g,council:edit&&{...locus,...edit}},ws,name==='shiftClaims'?name:'live');
    stats[name]=summary(run,full);
  }
  assert(full.votes.different>0);
  return {seed:line.seed,copies,votes:full.votes,stats};
}
console.log(JSON.stringify({history,messages,lines:lines.map(study)},null,2));
