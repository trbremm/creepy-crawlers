// The same two pressure waveguides and light-sensitive contacts in each lobe.
// No access to arm number, trial time, gap, expected choice or food coordinates.
export function channel(g){
  const n=g.spectrum?24:8;
  return {rings:g.periods.map(n=>Array(n).fill(0)),hold:Array(n).fill(0),
    weights:Array(n).fill(0),last:0,drive:0,flow:.5};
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
export function advance(r,g,pulse,light,cut={},illumination=0,decay=null){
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
  if(g.spectrum)return resonate(r,g,pulse,light,illumination,exposed,cut,a*c+b*d,b*c-a*d,decay);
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

// Difference phase advances by -1/35 turn per step. Multiplication generates
// all non-aliased joint modes. Skip the modes visible on just one ring.
const modes=Array.from({length:17},(_,j)=>j+1).filter(h=>h%5&&h%7);
const taper=modes.map(h=>(1+Math.cos(2*Math.PI*h/35))/2);
function resonate(r,g,pulse,light,mean,exposed,cut,x,y,decay){
  let u=1,v=0,i=0,total=0,current=0;
  for(let h=1;h<=17;h++){
    [u,v]=[u*x-v*y,v*x+u*y];
    if(h!==modes[i])continue;
    const j=2*i,w=r.weights[j],z=r.weights[j+1];
    const mass=cut.equal?1:cut.fixed?Number(h===cut.fixed):
      cut.gains?cut.gains[i]:(w*w+z*z)**4;
    current+=mass*(w*r.hold[j]+z*r.hold[j+1]);
    total+=mass;
    for(let k=j;k<=j+1;k++){
      if(exposed&&!cut.lock){
        const change=g.rate*Math.sign(light-mean)*r.hold[k]*(g.untapered?1:taper[i]);
        r.weights[k]=Math.max(-8,Math.min(8,r.weights[k]+change));
      }
      r.hold[k]=exposed?0:(decay??(cut.keepTrace?1:g.persist))*r.hold[k]+pulse*(k===j?u:v);
    }
    i++;
  }
  r.drive=total?current/total:0;
  r.flow=1/(1+Math.exp(-g.gain*r.drive));
  return r.flow;
}
