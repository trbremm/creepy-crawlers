import {bud,grow} from './sprout.js';
// The same two pressure waveguides and light-sensitive contacts in each lobe.
// No access to arm number, trial time, gap, expected choice or food coordinates.
export function channel(g){
  return {...(g.sprout?bud():{}),rings:g.periods.map(n=>Array(n).fill(0)),hold:Array(8).fill(0),
    weights:Array(8).fill(0),last:0,drive:0,flow:.5};
}
function project(ring,h){
  let x=0,y=0;
  for(let j=0;j<ring.length;j++){
    const a=2*Math.PI*h*j/ring.length;
    x+=ring[j]*Math.cos(a);
    y+=ring[j]*Math.sin(a);
  }
  return [x,y];
}
export function advance(r,g,pulse,light,cut={},illumination=0){
  // In the continuous variant a diffuse flash discharges the pressure
  // packets. The outgoing current decays independently of new plasticity.
  const exposed=g.coupled&&illumination>.001;
  if(exposed&&r.lit){
    r.drive*=g.persist;
    r.flow=1/(1+Math.exp(-g.gain*r.drive));
    r.last=light;
    return r.flow;
  }
  r.lit=exposed;
  // Packets move one edge per tick. The second impulse samples the arriving
  // packet before launching the next. The result enters next tick's valve.
  const wave=r.rings.map((ring,i)=>{
    if(cut.reverse===i)ring.push(ring.shift());
    else ring.unshift(ring.pop());
    const xy=project(ring,g.orders[i]);
    if((pulse&&(cut.shunt||g.coupled))||exposed)ring.fill(0);
    if(pulse)ring[0]+=pulse;
    return cut.drop===i?[0,0]:xy;
  });
  const [[a,b],[c,d]]=wave;
  if(g.sprout)return grow(r,g,pulse,light,illumination,exposed,a*c+b*d,b*c-a*d,cut);
  // Quadrature product with conjugation keeps only difference phase.
  const joint=cut.linear?[0,0,0,0]:g.beat?[a*c+b*d,b*c-a*d,0,0]:[a*c,a*d,b*c,b*d];
  const input=(cut.joint||g.coupled)?[0,0,0,0,...joint]:[a,b,c,d,...joint];
  const rise=Math.max(0,light-r.last);
  r.last=light;
  r.drive=0;
  for(let j=0;j<8;j++){
    r.drive+=r.weights[j]*r.hold[j];
    if(!cut.lock&&rise)r.weights[j]=Math.max(-1,Math.min(1,r.weights[j]+g.rate*rise*r.hold[j]));
    r.hold[j]=exposed?0:(cut.recent&&pulse?0:g.persist*r.hold[j])+pulse*input[j];
  }
  r.flow=1/(1+Math.exp(-g.gain*r.drive));
  return r.flow;
}
