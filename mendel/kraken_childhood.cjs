const parent=require('./kraken_ring.cjs');
function read(g){
  const v2=g?.version===2;
  if((!v2&&g?.version!==1)||Object.keys(g).sort().join()!==(v2?'gain,grow,parent,prune,rate,scent,version':'gain,grow,parent,prune,rate,version')||
     (v2&&(!Number.isFinite(g.scent)||g.scent<=0||g.scent>6))||
     ![g.rate,g.gain,g.grow,g.prune].every(x=>Number.isFinite(x)&&x>0&&x<=1)||
     g.prune>=g.grow)throw Error('Invalid nest');
  const {nodes,plasticity}=parent.read(g.parent);
  // Repeated binary motif. Only terminals contact the skin and motor plane.
  const layout=Array.from({length:15},(_,j)=>({
    parent:j?Math.floor((j-1)/2):-1,
    children:j<7?[2*j+1,2*j+2]:[],segment:j-7
  }));
  const {gain,rate,grow,prune}=g;
  return {nodes,plasticity:{...plasticity,nest:{layout,gain,rate,grow,prune,...(v2?{scent:g.scent}:{})}}};
}
module.exports={read};
