import {forecast,signals,propagate} from './surf.mjs';
import {step} from './pressure_only.mjs';

// Each segment has a fast contact pressure and a slow reservoir.
// At phase zero the direct inlet has already reached the sense plane.
export function charge(g,p,contact,phase,ungated=false){
  const aperture=ungated?1:1-Math.tanh(g.inhibition*p[0]);
  const ports=[[0,contact],[1,phase===0?0:contact*aperture]];
  if(g.echo&&phase&&contact)g.echo.forEach((at,k)=>ports.push([at,p[g.delays[k]]]));
  return step(g,p,ports);
}

export function read(g,p,level){
  return Math.max(level,Number(p[1]>=g.threshold));
}

export function sampleSkin(brain,g,d,phase){
  const level=new Uint8Array(64);
  const contacts=d.ncon?d.contact:null;
  for(let n=0;n<d.ncon;n++){
    const c=contacts.get(n);
    for(const geom of c.geom)if(geom>=1&&geom<=64)level[geom-1]=1;
    c.delete?.();
  }
  contacts?.delete?.();
  for(let i=0;i<8;i++){
    const skin=brain.lobes[i].skin??=Array.from({length:8},()=>g.sites.map(()=>0));
    for(let j=0;j<8;j++){
      const index=i*8+j;
      skin[j]=charge(g,skin[j],level[index],phase,brain.cut.openSkin);
    }
  }
}

export function readSkin(brain,g,touch){
  const sheet=brain.plasticity.surf;
  for(let i=0;i<brain.lobes.length;i++){
    const lobe=brain.lobes[i];
    const skin=lobe.skin??=Array.from({length:8},()=>g.sites.map(()=>0));
    const samples=[];
    for(let j=0;j<8;j++){
      const port=brain.cut.swapSkin?j^1:j;
      const raw=touch[i][port];
      if(!brain.cut.blindSkin)touch[i][port]=read(g,skin[j],touch[i][port]);
      if(sheet)samples[port]=signals(g,skin[j],raw,touch[i][port],brain.cut);
      skin[j][1]=0;
      if(g.echo)for(const at of g.echo)skin[j][at]=0;
    }
    if(sheet)forecast(sheet,lobe,samples);
  }
  if(sheet)propagate(sheet,brain.lobes,brain.cut);
}
