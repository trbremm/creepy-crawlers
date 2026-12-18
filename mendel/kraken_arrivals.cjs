// Additional read-only prediction tissue. No path to the actuator bus.
const parent=require('./kraken_rhythm.cjs');
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='parent,reach,version'||
     ![1,4].includes(g.reach))throw Error('Invalid forecast reach');
  const {plasticity}=parent.read(g.parent);
  const links=[-1,1,-2,2,-3,3,4].filter(i=>Math.abs(i)<=g.reach);
  return {depth:plasticity.depth,links,horizons:[1,2,4,8]};
}
module.exports={read};
