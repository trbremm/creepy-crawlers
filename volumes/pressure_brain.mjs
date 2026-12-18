import {chambers} from './power_cells.mjs';
import {tissue} from './voice.mjs';
import {develop} from './cajal_stop.mjs';

// Left and right chambers press on one compliant sensing cavity.
// Fresh exposure starts at mechanical rest. No cross-chamber signal edges.
export function expose({gene:g,tissue:mesh}, stimuli, cut={}) {
  const sites=Array.from({length:mesh.shape.reduce((a,b)=>a*b)},(_,i)=>i);
  const lobes=stimuli.map(({amplitude,port,time})=>{
    const local={...mesh};
    const s=tissue(local).save();
    s.v[mesh.inputs[port]]=amplitude;
    return {organ:tissue(local,s),local,time};
  });
  const volume=[1,1,1], readings=[];
  const cells=cut.geometry ? chambers(cut.geometry,cut.lock ? 0 : g.mobility) : null;
  for(let t=0;t<=g.ticks.at(-1);t++){
    // The central gauge reads its own wall position, before this tick's update.
    if(g.ticks.includes(t)){
      readings.push(cut.mute===t ? 0 : g.gauge*(1-volume[2]));
      if(cut.reset && t===g.ticks[0]) { volume.fill(1); cells?.reset(); }
    }
    if(t===g.ticks.at(-1)) break;
    const pressure=lobes.map(({organ,time},i)=>{
      const power=t<=time ? 0 : organ.displacement(sites).reduce((a,x)=>a+x*x,0)/sites.length;
      return 1+g.swelling*power/(power+g.half_power)-volume[i];
    });
    const center=1-volume[2];
    if(cells) volume.splice(0,3,...cells.step([...pressure,center]));
    lobes.forEach(({organ,time,local},i)=>{
      const move=(cells || cut.lock) ? 0 : g.mobility*(pressure[i]-center);
      volume[i]+=move;
      volume[2]-=move;
      local.damping=Math.min(.98,mesh.damping*Math.exp(-pressure[i]));
      if(t>=time) organ.step({});
    });
    if(volume.some(v=>!(v>0)) || Math.abs(volume.reduce((a,b)=>a+b)-3)>1e-12)
      throw Error('invalid partition displacement');
  }
  return readings;
}

export function brain(board,saved) {
  const pupil=develop(board,saved);
  return {
    observe(stimuli,cut){
      const x=expose(board,stimuli,cut);
      pupil.inspect(x,cut);
    },
    lookAgain(stimuli,price,cut){
      pupil.resample(expose(board,stimuli,cut),price,cut);
    },
    choose:pupil.choose, finish:pupil.finish, save:pupil.save
  };
}
