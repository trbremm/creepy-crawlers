const parent=require('./kraken_reward.cjs');
const genome={version:1,parent:parent.genome,satisfaction:{rate:.02,gain:6}};
function read(g){
  if(g?.version!==1||g.parent?.version!==2||
     Object.keys(g).sort().join()!=='parent,satisfaction,version'||
     !g.satisfaction||Object.keys(g.satisfaction).sort().join()!=='gain,rate')
    throw Error('Invalid satisfaction fields');
  const {rate,gain}=g.satisfaction;
  if(![rate,gain].every(Number.isFinite)||!(rate>0&&rate<1&&gain>0&&gain<=10))
    throw Error('Invalid satisfaction bounds');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,satisfaction:{rate,gain}}};
}
module.exports={genome,read};
