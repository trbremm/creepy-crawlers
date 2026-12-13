/* Post-development intervention on inherited phase. Keep wiring and stimulus fixed. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {signal,words,quantize,develop}=require('./genome_colonies.cjs');
const {lines}=require('./results/genome_colonies.json');
const {scenes,results}=require('./results/colony_checks.json');
const reports=[];
for(const {seed,best} of lines.filter(l=>!l.noCopy)){
  const net=develop(best.g),f=best.g.fire;
  const orig=results.find(l=>l.seed===seed&&!l.noCopy);
  assert.deepEqual(net,orig.net);
  const silence={cross:true};
  const removed={...net,nodes:net.nodes.map(c=>({...c,
    sense:f.sense*Math.cos(c.phase+f.tune),hold:f.hold*Math.sin(c.phase)}))};
  const fixed=structuredClone(removed);
  for(const c of fixed.nodes){
    const p=c.phase+net.groups[net.owners[c.id]].mark;
    c.sense=f.sense*Math.cos(p+f.tune);
    c.hold=f.hold*Math.sin(p);
  }
  assert.deepEqual(fixed,net);
  let a=0,b=0,both=0,worst=0,odd=0,restore=0;
  for(const scene of scenes){
    const raw=words.map(w=>signal(net,w,scene));
    for(const [i,w] of words.entries()){
      const z=signal(removed,w,scene).map(quantize);
      const ok=best.read.map(({sign,t},j)=>z[t]*sign===w[j]);
      a+=Number(ok[0]);b+=Number(ok[1]);both+=Number(ok.every(Boolean));
      worst=Math.max(worst,...signal(net,w,scene,silence).map(Math.abs));
      odd=Math.max(odd,...raw[i].map((x,t)=>Math.abs(x+raw[3-i][t])));
      assert.deepEqual(signal(fixed,w,scene),raw[i]);restore++;
    }
  }
  assert.equal(odd,0);assert.equal(worst,0);
  let flipError=null;
  if(seed===29){
    assert.equal(best.g.copy.mark,Math.PI);
    flipError=0;
    for(const e of net.events)for(const [i,j] of e.copy.entries())
      for(const k of ['sense','hold'])flipError=Math.max(flipError,Math.abs(net.nodes[j][k]+net.nodes[e.original[i]][k]));
    assert(flipError<1e-12);
  }
  reports.push({seed,a,b,both,maxCutSignal:worst,odd,restore,flipError});
}
console.table(reports);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(reports,null,2)+'\n',{flag:'wx'});
