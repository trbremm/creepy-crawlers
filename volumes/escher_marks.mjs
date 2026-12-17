// Four cue banks. The next movement depends on the pen's own motion.
// No path table, phase variable, creature, camera or target in perform().
import {tissue} from './voice.mjs';

export function develop({gene:g,tissue:mesh,receptors,sites},saved) {
  const sense=tissue({...mesh,substeps:g.clock});
  const hand=tissue({...mesh,substeps:g.output_ticks});
  const n=receptors.length;
  let rng=g.seed;
  const init=()=>((rng=(Math.imul(rng,1664525)+1013904223)>>>0)/2147483648-1)*g.initial;
  const s=saved ? structuredClone(saved) : {
    version:1,seed:g.seed,trials:0,
    weights:[Array.from({length:n},init),Array.from({length:n},init)],
    inverse:receptors.map(i=>receptors.map(j=>i===j ? 1/g.ridge : 0))
  };
  if(s.version!==1 || s.seed!==g.seed || !Number.isSafeInteger(s.trials) || s.trials<0 ||
     s.weights.length!==2 || s.inverse.length!==n ||
     ![...s.weights,...s.inverse].every(row=>row.length===n && row.every(Number.isFinite)))
    throw Error('Invalid mark memory');

  function move(cue,size,state,first,cut={}) {
    if(!Number.isInteger(cue)||cue<0||cue>3||!(size>0&&size<=2)) throw Error('bad drive');
    const signal=Array(n).fill(0);
    const feedback=cut.blind ? [0,0,0,0] : state;
    signal.splice(cue*6,6,size,first?size:0,...feedback);
    const field=sense.pulse(receptors,signal.map(v=>v*g.amplitude),sites,cut)
                     .map(v=>v/(g.amplitude*mesh.damping*mesh.axial**4));
    const currents=s.weights.map(row=>row.reduce((a,w,i)=>a+w*field[i],0));
    const velocity=hand.pulse([100,124],cut.mute?[0,0]:currents,[150,174])
                       .map(v=>v/(mesh.damping*mesh.axial**2));
    return {field,velocity};
  }

  function teach([cue,size,state,first,target],freeze) {
    const {field,velocity}=move(cue,size,state,first);
    // Recursive least squares on the displaced sheet. Keep the inverse
    // covariance for continued schooling, never consult it during drawing.
    if(!freeze) {
      const z=s.inverse.map(row=>row.reduce((a,p,i)=>a+p*field[i],0));
      const denom=1+z.reduce((a,v,i)=>a+v*field[i],0);
      z.forEach((v,i)=>{
        const gain=v/denom;
        s.inverse[i].forEach((_,j)=>s.inverse[i][j]-=gain*z[j]);
        s.weights.forEach((row,k)=>row[i]+=gain*(target[k]-velocity[k]));
      });
    }
    s.trials++;
    return velocity;
  }

  function perform([cue,size],cut={}) {
    let state=[0,0,0,0];
    const points=[[0,0]];
    for(let i=0;i<g.duration;i++) {
      const [u,v]=move(cue,size,state,i===0,cut).velocity;
      state=[state[0]+u/g.gear,state[1]+v/g.gear,u,v];
      if(!state.every(Number.isFinite)) throw Error('unstable motion');
      points.push(state.slice(0,2));
    }
    return points;
  }
  return {teach,perform,save:()=>structuredClone(s)};
}
