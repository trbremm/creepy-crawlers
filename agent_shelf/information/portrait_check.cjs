'use strict';
// Reference built separately from the eight requested values.
const fs = require('node:fs'), path = require('node:path');
const {founder,moves,scenes,run} = require('../../volumes/sex_predator.cjs');
const {develop} = require('../../volumes/genome_colonies.cjs');
const read = f => JSON.parse(fs.readFileSync(path.join(process.argv[2],f)));
const children = read('children.json');
const worlds = scenes(129013,16,true);
function reference([,,food,hunter,b,c,d,f]){
  const g = [11,29].map((id,i)=>{
    const part = structuredClone(founder(id)[0]);
    part.hunt = i===1;
    for(const h of part.heads) h.angle += [food,hunter][i]*Math.PI/2;
    return part;
  });
  const n = g[0].net;
  n.bud.stride = b?1.488:1.332;
  n.copy.distance = c?2.18:1.82;
  n.dock.reach = d?2.48:2.12;
  n.fire.gain = f?5.32:3.88;
  return g;
}
for(const {id,target,actual,mixed,grouped,routed,literal} of read('reads.json')){
  const g = children.find(x=>x.id===id)?.g;
  const ref = reference(target);
  const links = a=>develop(a[0].net).links;
  const exact = x=>JSON.stringify(target)===JSON.stringify(x);
  const result = literal ? {id,literal:exact(literal),written:exact(actual)} : {id,routed,mixed:exact(mixed),grouped:exact(grouped),written:exact(actual)};
  if(g){
    const m=moves(g), r=moves(ref);
    const matches=m.filter(([x,y],i)=>Math.hypot(x-r[i][0],y-r[i][1])<1e-8).length;
    const live=worlds.map(w=>run(m,w));
    Object.assign(result,{links:links(g),expected:links(ref),matches,
      meals:live.reduce((s,x)=>s+x.n,0),alive:live.reduce((s,x)=>s+x.alive,0)});
  }
  console.log(JSON.stringify(result));
}

