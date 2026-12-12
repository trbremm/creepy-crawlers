import model from './terrain-or.js';

// Breadth-first binary tree. Two binary decisions per square subdivision.
// Each contiguous group of four leaves belongs to a single patch.
export const warningPorts=[0,3,4,5,6];
// Trace the last update back from the requested readouts. Earlier
// recurrent updates keep the full field, including all leaf feedback.
const finalPoints=warningPorts.flatMap(node=>Array.from({length:8},(_,k)=>node*8+k));
export function upward(bits,ports=warningPorts,steps=model.steps,initial,trace){
  const n=model.edges.length;
  // Only the diagnostic replay seeds h. Each live query starts from zero.
  let h=initial ? Float64Array.from(initial) : new Float64Array(n);
  let next=new Float64Array(n);
  const drive=new Float64Array(n);
  for(let i=0;i<n;i++){
    const k=i%8, leaf=(i>>3)-15;
    drive[i]=model.bias[k]+(leaf<0 ? model.gfree[k] : model.gin[k]*(2*bits[leaf]-1));
  }
  for(let tick=0;tick<steps;tick++){
    const narrow=tick===steps-1 && ports===warningPorts && !trace;
    for(let p=0;p<(narrow ? finalPoints.length : n);p++){
      const i=narrow ? finalPoints[p] : p;
      const row=model.edges[i];
      let sum=model.selfGain*h[i]+drive[i];
      for(let j=0;j<row.length;j+=2)sum+=h[row[j]]*row[j+1];
      next[i]=.5*(h[i]+Math.tanh(sum));
    }
    [h,next]=[next,h];
    if(trace)trace(h,tick);
  }
  return ports.map(node=>{
    let value=model.offset;
    for(let k=0;k<8;k++)value+=h[node*8+k]*model.ro[k];
    return value;
  });
}

// Encode an address as the phase difference of the listening tree.
// One request per update, six more updates to drain the seven levels.
// A missing, rival or stale output never authorizes a memory access.
export function route(core,addresses,mute=false){
  if(!addresses.length)return [];
  const state=core.blank(), delivered=[];
  for(let t=0;t<addresses.length+6;t++){
    core.advance(state,0,0,addresses[t]??0,mute || t>=addresses.length,false,0);
    if(t<6)continue;
    const [leaf]=state.active;
    if(state.active.length===1 && leaf===addresses[t-6])delivered.push(leaf);
  }
  return delivered;
}

// Six rows of eight regions share one 128-leaf router. The row is
// the bank selector. Within a region interleave x and y address bits.
export function address([x,y]){
  const i=Math.floor(x*16), j=Math.floor(y*16);
  return (i>>2)*16+(i&2)*2+(j&2)*4+(i&1)+(j&1)*2;
}
