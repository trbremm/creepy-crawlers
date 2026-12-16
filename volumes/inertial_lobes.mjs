import {brain, tissueFactory, exchangeField} from './lobes.mjs';

// The two signed channels share the founder's 48 sites and 107 bonds.
// Acceleration enters on the two field faces. There is no clearance.
export function integrator(board,saved){
  const {volume, integration:{dt}}=board;
  const n=volume.part.weights.n;
  const faces=volume.part.weights.isf.flatMap((f,i)=>f?[i]:[]);
  const degree=new Uint16Array(n);
  for(const [i,j] of volume.bonds){degree[i]++;degree[j]++;}
  const gain=volume.material.diffusion/Math.max(...degree);
  const fields=[0,1].map(k=>saved?Float64Array.from(saved[k]):new Float64Array(n));
  const change=new Float64Array(n);
  function step(acceleration,elapsed=dt){
    return fields.map((field,k)=>{
      change.fill(0);
      exchangeField(volume.bonds,gain,field,change);
      for(let j=0;j<16;j++)change[faces[16*k+j]]+=acceleration[k]/16;
      let total=0;
      for(let i=0;i<n;i++){
        field[i]+=elapsed*change[i];
        total+=field[i];
      }
      return total;
    });
  }
  return {step,save:()=>fields.map(x=>[...x])};
}

export function create(board,ports,saved){
  const chain=brain(tissueFactory(board.volume),board.count,saved?.chain);
  const field=integrator(board,saved?.field);
  const mirror=([x,y])=>[x,-y];
  let started=saved?.started??false;
  function step(acceleration,elapsed){
    // At t=0 no interval has yet elapsed.
    const estimate=field.step(started?acceleration:[0,0],elapsed);
    started=true;
    const v=estimate.map(x=>x/board.volume.body.drive);
    const bank={zero:[0,0],estimate:v,acceleration:acceleration.map(x=>x/board.acceleration_scale),
      x:[v[0],0],y:[0,v[1]],mirror:mirror(v),reverse:v.map(x=>-x),double:mirror(mirror(v))};
    const ends=chain.step(ports.map(k=>bank[k]));
    const intent=ends[0].map((x,i)=>board.volume.body.drive*(x+(ends[1]?.[i]??x))/2);
    return {estimate,ends,intent};
  }
  return {step,save:()=>({started,field:field.save(),chain:chain.save()})};
}
