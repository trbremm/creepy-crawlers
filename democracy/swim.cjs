'use strict';
const assert=require('node:assert/strict');
const {live,mutate}=require('../volumes/genome_buds.cjs');
const {random,worlds}=require('../volumes/genome_foragers.cjs');
const {lines,testSeed}=require('../volumes/results/genome_buds.json');
const first=require('./allele.json').locus, revised=require('./revised.json').locus;

function evaluate(g,ws,mode='live'){
  const meter={runs:[],age:Array(80).fill(0),votes:{ticks:0,different:0}};
  const traces=[];
  for(const w of ws){
    const trace=[];
    live(g,w,mode,meter,trace);
    traces.push(trace.map(t=>[t.x,t.y,t.cells.length]));
  }
  return {runs:meter.runs,traces,votes:meter.votes};
}
function summary(run,reference){
  const totals={};
  for(const k of ['food','births','deaths','end'])totals[k]=run.runs.reduce((s,r)=>s+r[k],0);
  totals.changed=run.traces.filter((ts,i)=>ts.some(([x,y],j)=>
    Math.hypot(x-reference.traces[i][j][0],y-reference.traces[i][j][1])>1e-8)).length;
  totals.birthChanges=run.runs.filter((r,i)=>r.births!==reference.runs[i].births).length;
  return totals;
}
function probe(line){
  const base=line.best.g;
  const legacy=evaluate(base,worlds(testSeed,128,true));
  assert.deepEqual(legacy.runs,line.tests.live.runs);
  const parent={...base,council:revised},r=random(line.seed);
  const children=Array.from({length:64},()=>mutate(r,parent));
  assert(children.every(c=>c.council && c.council!==parent.council));
  const identical=children.filter(c=>JSON.stringify(c.council)===JSON.stringify(revised)).length;
  assert(identical && identical<64);
  const ws=worlds(91472,32);
  const original=evaluate(base,ws), full=evaluate(parent,ws);
  const stats={original:summary(original,original),first:summary(evaluate({...base,council:first},ws),original),
    revised:summary(full,original)};
  for(const key of ['neighbors','delay','drive','price','shortfall','square']){
    const edited={...parent,council:{...revised,[key]:key==='square'?false:0}};
    stats[key]=summary(evaluate(edited,ws),full);
  }
  const i=full.traces.findIndex((ts,i)=>ts.some((v,j)=>v[2]!==original.traces[i][j][2]));
  const t=i<0?-1:full.traces[i].findIndex((v,j)=>v[2]!==original.traces[i][j][2]);
  return {seed:line.seed,identical,legacy:legacy.runs.length,stats,
    firstCountChange:{world:i,t,old:original.traces[i]?.[t],now:full.traces[i]?.[t]}};
}
if(require.main===module)console.log(JSON.stringify(lines.map(probe),null,2));
module.exports={evaluate,summary};
