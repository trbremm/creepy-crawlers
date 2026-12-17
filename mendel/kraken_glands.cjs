const parent=require('./kraken_forecast.cjs');
const genome={version:1,parent:parent.genome,glands:{fast:.5,slow:.035,spread:.12,gain:2}};
function read(g){
  if(Object.keys(g).sort().join()!=='glands,parent,version'||g.version!==1||
    Object.keys(g.glands).sort().join()!=='fast,gain,slow,spread')throw Error('Invalid gland fields');
  const {fast,slow,spread,gain}=g.glands;
  if(![fast,slow,spread,gain].every(Number.isFinite)||
     !(slow>0&&fast>slow&&fast<=1&&spread>=0&&spread<=.5&&gain>0&&gain<=2))
    throw Error('Invalid gland bounds');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,glands:{fast,slow,spread,gain}}};
}
module.exports={genome,read};
