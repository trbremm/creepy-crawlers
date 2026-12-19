const parent=require('./kraken_childhood.cjs');
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='depth,parent,rate,version'||
     !Number.isInteger(g.depth)||g.depth<1||g.depth>96||
     !Number.isFinite(g.rate)||g.rate<=0||g.rate>1)throw Error('Invalid association');
  const {nodes,plasticity}=parent.read(g.parent);
  if(!plasticity.nest.scent)throw Error('Missing olfaction');
  return {nodes,plasticity:{...plasticity,association:{depth:g.depth,rate:g.rate}}};
}
module.exports={read};
