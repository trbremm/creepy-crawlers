const parent=require('./kraken_childhood.cjs');
function read(g){
  if(![1,2,3,4,5].includes(g?.version)||Object.keys(g).sort().join()!=='depth,parent,rate,version'||
     !Number.isInteger(g.depth)||g.depth<1||g.depth>96||
     !Number.isFinite(g.rate)||g.rate<=0||g.rate>1)throw Error('Invalid question genome');
  const {nodes,plasticity:p}=parent.read(g.parent);
  if(!p.nest.scent||p.ring.sectors.length!==8)throw Error('Incomplete anatomy');
  // One independent row per forecast. No selectable targets or privileged pair.
  const questions={...(g.version===5?{sectorWarning:true}:{}),...(g.version>=4?{episodes:true}:{}),...(g.version>=3?{phase:true}:{}),adapt:g.version===2,depth:g.depth,rate:g.rate,cortex:nodes.length,tree:p.nest.layout.length,head:1};
  return {nodes,plasticity:{...p,questions}};
}
module.exports={read};
