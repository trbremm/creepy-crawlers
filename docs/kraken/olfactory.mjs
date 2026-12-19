// A slow adapting receptor and a faster response at each address.
// Mantle receptors and arm chemoreceptors converge in a separate central layer.
export function smell(brain,s){
  const gain=brain.plasticity.nest.scent,c=brain.cut;
  const odor=brain.lobes.map((l,i)=>{
    const o=l.odor??={slow:Array(9).fill(0),fast:Array(9).fill(0),bulb:0};
    const j=c.shiftSmell?(i+4)%8:i;
    const raw=[s.nose[j],...s.chemical[j]];
    const last=o.fast;
    const fast=raw.map((v,k)=>last[k]+.38*((c.noSmell?0:v)-last[k]));
    const pulse=fast.map((v,k)=>Math.tanh(gain*(v-.72*o.slow[k])));
    const slow=o.slow.map((v,k)=>v+.018*(last[k]-v));
    const bulb=.65*o.bulb+.35*(.55*pulse[0]+.45*pulse.slice(1).reduce((a,b)=>a+b)/8);
    l.odor={fast,slow,bulb};
    return {bulb,local:pulse.slice(1)};
  });
  return {...s,odor};
}
