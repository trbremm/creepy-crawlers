// A bounded sensory and aperture grammar, with no source lookup table.
const parent=require('./kraken_rhythm.cjs');
function read(g){
  if(![1,2,3,4,5,6].includes(g?.version)||Object.keys(g).sort().join()!=='explore,floor,parent,seed,version'||
     !Number.isInteger(g.seed)||g.seed<1||g.seed>1e6||
     !Number.isFinite(g.explore)||g.explore<=0||g.explore>1||
     !Number.isFinite(g.floor)||g.floor<.1||g.floor>100)throw Error('Invalid inquiry genome');
  const body=parent.read(g.parent);
  const cells=Array.from({length:4},()=>({
    contacts:Array.from({length:4},()=>({n:0,mean:0,sum:0})),
    overlaps:Array.from({length:4},()=>Array.from({length:2},()=>({bias:0,slope:0,n:0})))
  }));
  if(g.version>=2){
    for(const c of cells){
      delete c.overlaps;
      delete c.contacts;
      c.fields=[2,3,3].map(n=>({n:0,m:Array(n).fill(0),s:Array.from({length:n},()=>Array(n).fill(0))}));
    }
  }
  return {...body,organ:{...(g.version===6?{compact:true}:{}),...(g.version===5?{mixed:true}:{}),...(g.version>=3?{bridge:true}:{}),cells,floor:g.floor,explore:g.explore,rng:g.seed}};
}
module.exports={read};
