'use strict';

const {random} = require('../genome_foragers.cjs');
const {develop,signal,fields,vary} = require('../genome_colonies.cjs');

// Keep the centre bit and neighbour count as distinct ranges on one signed
// input axis: c=-1 maps to [-5,-1], c=+1 to [5,9].  The second input is held
// at zero. All scenes are fixed across genomes; the host supplies the CA rule.
const scenes = Array.from({length:18},(_,index)=>{
  const c=Math.floor(index/9) ? 1 : -1;
  const n=index%9;
  return {word:[1,1],scene:{amp:[c*5+n/2,0],points:fields}};
});
function features(g,cut={}){
  const net=develop(g);
  return scenes.map(({word,scene})=>Array.from(signal(net,word,scene,cut)));
}
function search(seed,score){
  const r=random(seed);
  let best=null;
  let genome=null;
  for(let i=0;i<300;i++){
    const candidate=i===0 || !genome ? vary(r) : vary(r,genome);
    const value=Number(score(features(candidate)));
    if(Number.isFinite(value) && (best===null || value>best.score)){
      best={score:value}; genome=candidate;
    }
  }
  if(!genome) throw new Error('score returned no finite value for 300 candidates');
  return genome;
}
module.exports={features,search};
