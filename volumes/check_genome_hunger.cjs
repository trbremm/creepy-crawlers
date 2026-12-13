/* node volumes/check_genome_hunger.cjs [new-report.json] */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {live}=require('./genome_buds.cjs');
const {worlds}=require('./genome_foragers.cjs');
const {run,motor,digest}=require('./genome_hunger.cjs');
const frozen=require('./results/genome_hunger.json');
assert.equal(frozen.digest,digest);
const seed=6920000,ws=worlds(seed,256,true);
function replay(w,t,trace=null){
  return live(motor,w,'live',null,trace,26,null,{start:0,onset:t??Infinity});
}
const timings=Array.from({length:41},(_,i)=>i===40?null:i);
const quiet=ws.map(w=>{const trace=[];replay(w,null,trace);return trace});
const table=ws.map(w=>timings.map(t=>Number(replay(w,t)>0)));
const sum=a=>a.reduce((s,n)=>s+n,0);
const fixed=timings.map((_,t)=>sum(table.map(row=>row[t])));
const reachable=sum(table.map(row=>Math.max(...row)));
const original=sum(table.map(row=>Math.max(...[5,10,15,20,40].map(t=>row[t]))));
// Conservative test-set upper bound over any static, rising or falling
// centre-scent threshold. Up to the first pulse the trajectory is identical.
function threshold(sign){
  const events=[];
  quiet.forEach((frames,i)=>frames.forEach((f,t)=>{
    events.push({i,t,v:sign*12/(12+(f.fx-f.x)**2+(f.fy-f.y)**2)});
  }));
  events.sort((a,b)=>b.v-a.v);
  const first=ws.map(()=>40);
  let score=fixed[40],best={hit:score,t:null};
  events.forEach(({i,t,v},k)=>{
    if(t<first[i]){
      score+=table[i][t]-table[i][first[i]];first[i]=t;
    }
    if(v!==events[k+1]?.v && score>best.hit)best={hit:score,t:v*sign};
  });
  return best;
}
const controls={fixed,reachable,original,rising:threshold(1),falling:threshold(-1)};
console.log('fixed peak',Math.max(...fixed),'tick',fixed.indexOf(Math.max(...fixed)),controls);
function test(line){
  const g=line.best.g;
  const rows=ws.map((w,i)=>{
    const trace=[],record=[];
    const a=run(g,w,true,'live',trace,record);
    const fed=run(g,w,false);
    for(const [result,frames] of [[a,trace],[fed,[]]]){
      if(frames!==trace)run(g,w,false,'live',frames);
      const standalone=[];
      assert.equal(replay(w,result.t,standalone),result.food);
      assert.deepEqual(frames,standalone);
      const stop=result.t??40;
      assert.deepEqual(frames.slice(0,stop),quiet[i].slice(0,stop));
    }
    const decision=record.at(-1);
    return {i,t:a.t,hit:Number(a.food>0),meals:a.food,fed:fed.t,cells:decision.count,
      inputs:decision.inputs,ancestor:run(line.ancestor.g,w,true).t,
      mute:run(g,w,true,'mute').t,mirror:run(g,w,true,'mirror').t,
      center:run(g,w,true,'center').t};
  });
  const score=k=>sum(rows.map(r=>table[r.i][r[k]??40]));
  const histogram=timings.map(t=>rows.filter(r=>r.t===t).length);
  const hits=score('t'),fed=rows.filter(r=>r.fed!==null).length;
  // Exact expectation under all random assignments of the observed latencies.
  const shuffled=sum(fixed.map((n,i)=>n*histogram[i]))/ws.length;
  const stats={hits,pulses:ws.length-histogram[40],fed,meals:sum(rows.map(r=>r.meals)),
    shuffled,hungerOff:score('fed'),ancestor:score('ancestor'),mute:score('mute'),
    mirror:score('mirror'),center:score('center'),
    mirrorSwap:sum(rows.map(r=>table[r.i][rows[r.i^1].t??40])),
    changed:rows.filter(r=>r.t!==r.mirror).length,connectedPulses:rows.filter(r=>r.t!==null&&r.inputs>0).length,
    winsOverSilence:rows.filter(r=>r.hit&&!table[r.i][40]).length,
    lostToSilence:rows.filter(r=>!r.hit&&table[r.i][40]).length};
  console.log(line.seed,stats,histogram);
  return {seed:line.seed,stats,histogram,rows};
}
const results=frozen.lines.map(test);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({seed,controls,table,results})+'\n',{flag:'wx'});
