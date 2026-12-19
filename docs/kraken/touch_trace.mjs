import {step} from './pressure_only.mjs';

// Each segment has a fast contact pressure and a slow reservoir.
// At phase zero the direct inlet has already reached the sense plane.
export function charge(g,p,contact,phase,ungated=false){
  const aperture=ungated?1:1-Math.tanh(g.inhibition*p[0]);
  return step(g,p,[[0,contact],[1,phase===0?0:contact*aperture]]);
}

export function read(g,p,level){
  return Math.max(level,Number(p[1]>=g.threshold));
}

export function sampleSkin(brain,g,d,phase){
  const level=new Uint8Array(64);
  for(let n=0;n<d.ncon;n++){
    const c=d.contact.get(n);
    for(const geom of c.geom)if(geom>=1&&geom<=64)level[geom-1]=1;
    c.delete?.();
  }
  for(let i=0;i<8;i++){
    const skin=brain.lobes[i].skin??=Array.from({length:8},()=>[0,0]);
    for(let j=0;j<8;j++){
      const index=i*8+j;
      skin[j]=charge(g,skin[j],level[index],phase,brain.cut.openSkin);
    }
  }
}

export function readSkin(brain,g,touch){
  for(let i=0;i<8;i++){
    const skin=brain.lobes[i].skin;
    if(!skin)continue;
    for(let j=0;j<8;j++){
      const port=brain.cut.swapSkin?j^1:j;
      if(!brain.cut.blindSkin)touch[i][port]=read(g,skin[j],touch[i][port]);
      skin[j][1]=0;
    }
  }
}
