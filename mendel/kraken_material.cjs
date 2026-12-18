const parent=require('./kraken_active.cjs');
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='gain,parent,version'||
     !Number.isFinite(g.gain)||g.gain<0||g.gain>.2)throw Error('Invalid transmission gain');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,material:{gain:g.gain}}};
}
module.exports={read};
