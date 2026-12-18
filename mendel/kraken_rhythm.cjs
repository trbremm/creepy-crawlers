const parent=require('./kraken_material.cjs');
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='activity,explore,parent,rate,seed,version'||
     !Number.isInteger(g.seed)||g.seed<1||g.seed>1e6||
     ![g.rate,g.explore,g.activity].every(v=>Number.isFinite(v)&&v>=0&&v<=1))
    throw Error('Invalid local learning genome');
  const {nodes,plasticity}=parent.read(g.parent);
  const {seed,rate,explore,activity}=g;
  return {nodes,plasticity:{...plasticity,rhythm:{seed,rate,explore,activity}}};
}
module.exports={read};
