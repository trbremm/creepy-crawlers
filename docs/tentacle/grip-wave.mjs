// A single real field, sampled at two points per cup. Each mode turns
// another half turn at the seam. Products of any two modes have integer
// frequencies, so the sampled cosine/sine axes are mutually orthogonal.
const bases=new Map();
function gripBasis(count) {
  if(!bases.has(count)) {
    const size=2*count;
    const axes=fn=>Array.from({length:count},(_,k)=>
      Float64Array.from({length:size},(_,i)=>fn(2*Math.PI*(k+.5)*i/size)));
    bases.set(count,{request:axes(Math.cos),support:axes(Math.sin)});
  }
  return bases.get(count);
}

function add(field,axis) {
  for(let i=0;i<field.length;i++) field[i]+=axis[i];
}
function project(field,axis) {
  let sum=0;
  for(let i=0;i<field.length;i++) sum+=field[i]*axis[i];
  return 2*sum/field.length;
}

// One physical control interval per frame. The previous mixed field is
// the only memory here. Relative phase needs no separate clock.
export function gripWave(count) {
  const {request,support}=gripBasis(count);
  const field=new Float64Array(2*count);
  return {
    // A candidate is the local index among outer cups, or -1 for silence.
    // Read the old frame before overwriting it with the new request.
    listen(candidate,donor) {
      let power=0, loaded=false;
      if(candidate>=0) {
        const delayed=project(field,request[candidate]);
        // A fresh request contributes one. Only a matching delayed wave
        // lifts power from 1/4 to 1. Two powered contacts return load 2.
        power=(1+delayed)**2/4;
        const load=project(field,support[donor])+project(field,support[candidate]);
        loaded=load>1.5;
      }
      field.fill(0);
      if(candidate>=0) add(field,request[candidate]);
      return {power,loaded};
    },
    // Superpose every powered contact, including unrelated neighbours.
    finish(pressure,suck,first) {
      for(let i=0;i<count;i++) if(pressure[first+i]>0 && suck[first+i]>0)
        add(field,support[i]);
    }
  };
}
