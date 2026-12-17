const parent=require('./kraken_satisfaction.cjs');
const genome={version:1,parent:parent.genome,curiosity:{fast:.12,slow:.012,sensitivity:8,gain:.45}};
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='curiosity,parent,version'||
     !g.curiosity||Object.keys(g.curiosity).sort().join()!=='fast,gain,sensitivity,slow')
    throw Error('Invalid curiosity fields');
  const {fast,slow,sensitivity,gain}=g.curiosity;
  if(!Object.values(g.curiosity).every(Number.isFinite)||
     !(slow>0&&slow<fast&&fast<=1&&gain>0&&gain<=1&&sensitivity>0&&sensitivity<=20))
    throw Error('Invalid curiosity bounds');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,curiosity:{...g.curiosity}}};
}
module.exports={genome,read};
