// Development grammar. No response tables, feedback targets or action list.
const parent=require('./kraken_rhythm.cjs');
function read(g){
  if(![1,2].includes(g?.version)||Object.keys(g).sort().join()!=='budget,depth,gain,parent,seed,version'||
     !Number.isFinite(g.budget)||g.budget<=0||g.budget>.4||
     !Number.isInteger(g.depth)||g.depth<4||g.depth>16||
     !Number.isFinite(g.gain)||g.gain<=0||g.gain>.4||
     !Number.isInteger(g.seed)||g.seed<1||g.seed>1e6)throw Error('Invalid probe organ');
  const body=parent.read(g.parent);
  const cells=Array.from({length:8},(_,id)=>({
    rng:(g.seed^Math.imul(id+1,g.version===1?0x9e3779b9:0x85ebca6b))>>>0,
    contacts:Array.from({length:8*g.depth},()=>({correlation:0,weight:0,direct:0,combined:0}))
  }));
  return {...body,organ:{cells,budget:g.budget,gain:g.gain,depth:g.depth,total:Array(g.depth*8).fill(0),trace:Array(g.depth*8).fill(0),age:0}};
}
function temporal(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='memory,parent,version'||
     !Number.isInteger(g.memory)||g.memory<1||g.memory>3)throw Error('Invalid memory');
  const compiled=read(g.parent);
  return {...compiled,organ:{...compiled.organ,memory:g.memory,buffer:[]}};
}
module.exports={read,temporal};
