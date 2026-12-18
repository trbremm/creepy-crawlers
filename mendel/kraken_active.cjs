const parent=require('./kraken_curiosity.cjs');
const limits=[2,.6,1,.6,3,.7,.9,.09];
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='mantle,parent,version'||
     !Array.isArray(g.mantle)||g.mantle.length!==limits.length||
     !limits.every((x,i)=>Number.isFinite(g.mantle[i])&&Math.abs(g.mantle[i])<=x))
    throw Error('Invalid mantle genes');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,mantle:g.mantle.slice()}};
}
function breed(random,base=null){
  const mantle=limits.map((limit,i)=>{
    const step=(2*random()-1)*limit;
    return base?Math.max(-limit,Math.min(limit,base.mantle[i]+step*.28)):step;
  });
  return {version:1,parent:parent.genome,mantle};
}
module.exports={read,breed};
