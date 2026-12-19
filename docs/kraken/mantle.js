import {transmit} from './material.js';
// Repeated across eight lobes, eight hinge positions and three planes.
// All reads are from earlier states. Mirrored terminals share their weights.
export function growMantle(){
  return Array.from({length:8},()=>[0,0,0]);
}
export function mantle(lobes,s,genes,cut,material){
  const [side,own,feedback,spread,bias,contact,leak,old]=genes;
  const next=lobes.map((l,i)=>{
    const get=j=>lobes[(i+j+8)%8].mantle;
    const prev=get(0);
    return prev.map(([light,relay,motor],k)=>{
      const near=j=>prev[k+j]?.[2]??0;
      const left=get(-1)[k][0],right=get(1)[k][0];
      return [
        Math.tanh((cut.blind?0:s.eye[cut.mirror?7-i:i])*3),
        Math.tanh(side*(s.stem?.[i].contrast??(left-right))+(s.stem?.[i].pressure??0)+(s.nested?.[i].leaf[k]??0)+own*light+feedback*motor+spread*(near(-1)+near(1))),
        Math.tanh(leak*motor+(cut.sever?0:relay)+contact*s.touch[i][k])
      ];
    });
  });
  const torque=[],suck=[];
  next.forEach((plane,i)=>{
    const l=lobes[i];
    l.mantle=plane;
    const v=material?l.history[0].map((x,j)=>x*transmit(l,j,material,cut)):l.history[0];
    torque.push(plane.map((p,k)=>cut.quiet?0:.24*Math.tanh(p[2]+old*(v[k]-v[15-k]))));
    suck.push(plane.map((p,k)=>cut.quiet||cut.dry?0:Math.max(0,Math.tanh(bias*p[0]+old*v[16+k]))));
  });
  return {torque,suck,jet:0,steer:0};
}
