/* node volumes/hunger_pair.cjs [new-report.json] [even world index] */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {live}=require('./genome_buds.cjs');
const {worlds}=require('./genome_foragers.cjs');
const {run,motor}=require('./genome_hunger.cjs');
const {seed,table,results}=require('./results/hunger_checks.json');
const {lines}=require('./results/genome_hunger.json');
const ws=worlds(seed,256,true);
function compare(l){
  const old=i=>[5,10,15,20,40].some(t=>table[i][t]);
  const overlap=l.rows.filter(r=>r.hit&&old(r.i)).length;
  const novel=l.stats.hits-overlap;
  const count=k=>l.rows.filter(r=>r[k]!==null).length;
  function pair(r){
    const s=l.rows[r.i^1];
    return r.i%2===0&&r.hit&&s.hit&&!table[r.i][s.t??40]&&!table[s.i][r.t??40];
  }
  const first=l.rows.find(pair).i;
  const two=l.rows.find(r=>pair(r)&&r.t!==null&&l.rows[r.i^1].t!==null).i;
  return {seed:l.seed,overlap,novel,missedOld:108-overlap,mirrorFires:count('mirror'),
    first,two,firstChoices:[l.rows[first].t,l.rows[first+1].t]};
}
const summary=results.map(compare);
console.table(summary);
const start=Number(process.argv[3]??summary.at(-1).two);
assert(Number.isInteger(start)&&start%2===0&&start>=0&&start<ws.length);
const g=lines.find(l=>l.seed===47).best.g;
const rows=results.find(l=>l.seed===47).rows;
function show(i){
  const w=ws[i],trace=[],neural=[];
  const chosen=run(g,w,true,'live',trace,neural);
  const fed=run(g,w,false);
  const other=rows[i^1].t;
  const alternate=[];
  const swapFood=live(motor,w,'live',null,alternate,26,null,{start:0,onset:other??Infinity});
  const path=frames=>frames.map(f=>[f.x,f.y]);
  const result={i,target:w[0],chosen,fed,other,swapFood,cells:neural.at(-1).count,
    firstFull:trace.find(f=>f.food)?.t??(chosen.food?40:null)};
  console.log(result);
  return {...result,neural,path:path(trace),swapped:path(alternate)};
}
const pair=[show(start),show(start+1)];
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({summary,pair},null,2)+'\n',{flag:'wx'});
