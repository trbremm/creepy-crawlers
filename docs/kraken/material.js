// Local limit of hyper_shelf/material.py. Existing axons carry signals between
// cells. No second spatial kernel. Two 10 ms substeps per neural sample.
export function tissue(){
  return Array.from({length:32},()=>({bend:0,rest:0}));
}
const relax=-Math.expm1(-.01/.08), write=-Math.expm1(-.01/.4);
export function deform(m,x,plastic=true){
  for(let i=0;i<2;i++){
    const target=Math.min(1,Math.max(-1,m.rest+.75*x));
    m.bend+=relax*(target-m.bend);
    const strain=m.bend-m.rest;
    if(plastic)m.rest=Math.min(.35,Math.max(-.35,m.rest+
      write*Math.abs(x)*Math.sign(strain)*Math.max(0,Math.abs(strain)-.3)));
  }
}
export function transmit(l,id,g,cut){
  return !g||cut.rigid?1:1+g.gain*l.material[id].bend;
}
