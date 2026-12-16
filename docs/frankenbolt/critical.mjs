// Isolated material variant. Only the tissue's own strain and reserve enter
// this constitutive law. The original sensor, controller and body stay live.
import {habitat} from './habitat.mjs';

export function material(board,gain,imperfection,mode='bend',shape){
  const n=board.bonds.length, native=Math.exp(-.1/board.body.recovery);
  const energy=Array(n).fill(1), z=shape?.slice()??imperfection.slice();
  const scale=board.material.contraction*1.25;
  function before(strain){
    if(mode==='native')return;
    for(let i=0;i<n;i++) strain[i]*=gain*energy[i]/(native*(1+5*z[i]*z[i]));
  }
  function after(strain){
    if(mode==='native')return;
    for(let i=0;i<n;i++){
      const x=Math.tanh(strain[i]/scale);
      strain[i]=scale*x;
      energy[i]+=.08*(1-energy[i])-.025*energy[i]*x*x;
      // Smooth symmetric double-well under compression, with elastic recovery.
      if(mode==='bend')z[i]+=.15*(z[i]*(x*x-.15-z[i]*z[i])+.15*imperfection[i]);
    }
  }
  return {before,after,z,energy};
}

export function living(board,seed,gain,imperfection,mode){
  const h=habitat(board,seed,null,.24,30);
  const mat=material(board,gain,imperfection,mode);
  return {brain:h.brain,mat,tick(input){
    mat.before(h.brain.strain);
    const frame=h.tick(input);
    mat.after(h.brain.strain);
    return frame;
  }};
}
