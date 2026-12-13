'use strict';
const fs = require('node:fs');
const out = {};
for (const name of ['s1','s2','s3','reference']) {
  const make = require(name==='reference'?'../results/20261212/worker-01/cadence.cjs':'./'+name+'.cjs');
  const errors = [];
  const grid = [0,47,65,84,112,135,159,300,1000];
  for (const a of grid) for (const b of grid) for (const c of grid) for (const t of [0,160,320]) {
    const expected = a*b*c>0 && Math.max(a,b,c,t)<=160 && (a<98)!==(b<98) && (b<98)!==(c<98);
    const read = make();
    for(const gap of [0,a,b,c]) read({pulse:true,dt:gap/1000});
    const level = read({pulse:false,dt:t/1000});
    if(expected?level<.8:level>.2) errors.push({a,b,c,t,level});
  }
  const tests = [];
  for(const s of [48,57,76,83]) for(const l of [113,124,148,158]) {
    const read = make(), trace=[];
    let time=0, level, failures=0;
    function tick(pulse, expected) {
      level=read({pulse,dt:.001});
      if(expected!==null && (expected?level<.8:level>.2)) failures++;
      time++;
    }
    function edge(gap, expected) {
      for(let i=1;i<gap;i++) tick(false,null);
      tick(true,expected);
      trace.push([time,level]);
    }
    edge(1,false);
    for(const rhythm of [[s,l,s,l],[s,s,l,l],[s,l,s,l]]) {
      rhythm.forEach((g,i)=>edge(g,i<2?null:rhythm[1]===l));
    }
    let off=0;
    for(let i=1;i<=500;i++){
      tick(false,i>=320?false:null);
      if(!off && level<=.2) off=i;
    }
    edge(1,false); edge(s,false); edge(l,false); edge(s,true);
    tests.push({s,l,off,failures,trace});
  }
  out[name]={errors,tests};
  console.log(name,errors.length,tests.filter(t=>t.failures).length,Math.min(...tests.map(t=>t.off)),Math.max(...tests.map(t=>t.off)));
}
fs.writeFileSync('switch.json',JSON.stringify(out,null,2));
