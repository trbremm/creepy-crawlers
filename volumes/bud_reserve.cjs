/* Paired confirmation. First depletion includes the tick on which the bank hits zero. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {live}=require('./genome_buds.cjs');
const {worlds}=require('./genome_foragers.cjs');
const {lines,testSeed}=require('./results/genome_buds.json');
const ws=worlds(testSeed,128,true);
const mean=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:null;
function compare(line){
  const conditions=[];
  let earlier=0,diverged=0;
  for(const stock of [26,39])for(const mode of ['live','rich']){
    const m={runs:[],age:Array(80).fill(0)},audits=[];
    ws.forEach((w,i)=>{
      const audit={first:null,before:0,after:0}, original=[];
      const fork=stock===26&&mode==='live';
      live(line.best.g,w,mode,m,fork?original:null,stock,audit);
      assert.equal(audit.before+audit.after,m.runs[i].deaths);
      audits.push(audit);
      if(fork){
        const cut=[];
        assert.equal(live(line.best.g,w,'lateral',null,cut),line.tests.lateral.runs[i].food);
        const t=original.findIndex((f,j)=>Math.abs(f.turn-cut[j].turn)>1e-10);
        if(t>=0){
          diverged++;
          const a=original[t].cells,b=cut[t].cells;
          if(a.length===b.length && a.every((c,k)=>c.id===b[k].id &&
             c.x===b[k].x && c.y===b[k].y && c.e===b[k].e)) earlier++;
        }
      }
    });
    if(stock===26)assert.deepEqual(m,line.tests[mode]);
    const depleted=audits.filter(a=>a.first!==null);
    conditions.push({stock,flow:mode==='live'?.54:.72,
      meals:m.runs.reduce((s,r)=>s+r.food,0),peak:mean(m.runs.map(r=>r.peak)),
      end:mean(m.runs.map(r=>r.end)),empty:depleted.length,first:mean(depleted.map(a=>a.first)),
      before:mean(audits.map(a=>a.before)),after:mean(audits.map(a=>a.after))});
  }
  console.log(line.seed,earlier,diverged);console.table(conditions);
  return {seed:line.seed,earlier,diverged,conditions};
}
const results=lines.map(compare);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(results,null,2)+'\n',{flag:'wx'});
