'use strict';
// Invert the horizontal single-light renderer only. No estimator sees pose or distance.
const {rad}=require('./viewpoint.cjs');
const {Fly,ommatidia}=window.RhythmFlight;
const constants=window.FLY_PARTS.consts;
const radius=constants.FR;
const step=2*Math.PI/12;
const f=new Fly([0,0,.2],0);

function estimate(ring){
  const k=ring.indexOf(Math.max(...ring));
  const [l,m,r]=[-1,0,1].map(j=>Math.log(ring[(k+j+12)%12]-.05));
  const size2=step**2/(2*m-l-r)-(step/2)**2;
  return size2>0 ? radius/Math.tan(Math.sqrt(size2)) : Infinity;
}
function image(angle,d,scale){
  // Synthetic equal-size control. Restore the source constant before decoding.
  try{
    constants.FR=radius*scale;
    return ommatidia(f,[d*Math.cos(angle),d*Math.sin(angle),.2],'h');
  } finally { constants.FR=radius; }
}
function audit(near,offset){
  const far=.22, split=(near+far)/2;
  let peak=0, collapsed=0, byteCorrect=0, exactCorrect=0, identicalBytes=0;
  for(let i=-6;i<6;i++){
    const angle=(2.5*i+offset)*rad;
    const rings=[near,far].map(d=>image(angle,d,1));
    const bytes=rings.map(r=>r.map(x=>Math.round(x*255)/255));
    const scaled=image(angle,near,(near+1e-9)/(far+1e-9));
    if(rings[1].every((v,k)=>Math.abs(v-scaled[k])<1e-12)) collapsed++;
    if(bytes[0].every((v,k)=>v===bytes[1][k])) identicalBytes++;
    for(const [j,d] of [near,far].entries()){
      const x=estimate(rings[j]);
      peak=Math.max(peak,Math.abs(x-d));
      exactCorrect+=Number((x<split)===(d<split));
      byteCorrect+=Number((estimate(bytes[j])<split)===(d<split));
    }
  }
  return {near,far,offset,peak,exactCorrect,byteCorrect,collapsed,identicalBytes};
}
console.log(JSON.stringify([.10,.18].flatMap(d=>[0,1.25].map(o=>audit(d,o))),null,2));
