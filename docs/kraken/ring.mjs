import {step} from './pressure_only.mjs';
// The ring and visual field live in the saved volume. No access to body coordinates.
export function relay(brain,s){
  const g=brain.plasticity.ring,c=brain.cut;
  const root=brain.lobes[0],p=root.field??=g.sites.map(()=>0);
  const ports=[];
  g.sectors.forEach(({eye,up},i)=>{
    const l=brain.lobes[i];
    const residual=s.touch[i].reduce((x,v,k)=>x+v-(c.persistUp===i?l.learn[k].last:l.learn[k].forecast),0);
    ports.push([eye,.4*s.eye[i]],[up,c.muteUp===i?0:Math.tanh(residual)]);
  });
  const q=root.field=step(g,p,ports);
  if(c.noWrite)for(const a of g.sectors)q[a.memory]=p[a.memory];
  const eye=g.sectors.map(a=>c.noReturn?p[a.eye]:q[a.down]);
  const stem=g.sectors.map((a,i)=>{
    const left=g.sectors[(i+7)%8],right=g.sectors[(i+1)%8];
    return {contrast:Math.tanh(3*eye[(i+7)%8])-Math.tanh(3*eye[(i+1)%8]),
      pressure:c.noRing?0:g.gain*(q[left.ring]+q[right.ring])};
  });
  return {...s,eye,stem};
}
