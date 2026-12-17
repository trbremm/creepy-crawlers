const parent=require('./kraken_glands.cjs');
const first={version:1,parent:parent.genome,reward:{
  half:25,scale:.01,release:.12,trace:.04,rate:.012,limit:.2
}};
const genome={...first,version:2,reward:{...first.reward,memory:250}};
function read(g){
  const second=g?.version===2;
  if((!second&&g?.version!==1)||Object.keys(g).sort().join()!=='parent,reward,version'||
     !g.reward||Object.keys(g.reward).sort().join()!==
     (second?'half,limit,memory,rate,release,scale,trace':'half,limit,rate,release,scale,trace'))
    throw Error('Invalid reward fields');
  const {half,scale,release,trace,rate,limit}=g.reward;
  if(!Object.values(g.reward).every(Number.isFinite)||!Number.isInteger(half)||half<2||half>100||
     !(scale>0&&scale<=1&&release>0&&release<=1&&trace>0&&trace<=1&&rate>0&&rate<=.1&&limit>0&&limit<=.5))
    throw Error('Invalid reward bounds');
  if(second&&(!Number.isInteger(g.reward.memory)||g.reward.memory<2*half||g.reward.memory>500))
    throw Error('Invalid memory');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,reward:{...g.reward}}};
}
module.exports={genome,first,read};
