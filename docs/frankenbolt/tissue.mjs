// Live fly_field_adder cell update from volumes.portable.FieldRunner.
// Two field ports, one cloud. No trial clock, hand, teacher or world access.
export function field(part, old, a, b) {
  const {weights:w,alpha}=part, {i,j,w:gain}=w.W;
  const next=Array(w.n).fill(0);
  for(let k=0;k<i.length;k++) next[i[k]]+=gain[k]*old[j[k]];
  let x=0,y=0;
  for(let k=0;k<w.n;k++){
    if(w.isf[k]) next[k]=a[0]*w.fa[k][0]+a[1]*w.fa[k][1]+b[0]*w.fb[k][0]+b[1]*w.fb[k][1];
    else next[k]=(1-alpha)*old[k]+alpha*Math.tanh(w.A[k]*old[k]+next[k]+w.base[k]);
    if(w.sl[k]===1){ x+=next[k]*w.rd[k][0]; y+=next[k]*w.rd[k][1]; }
  }
  return {next,arrow:[x,y]};
}

const clip=x=>Math.min(1,Math.max(0,x));
export function birth(board, seed, rest){
  const zeros=()=>Array(board.bonds.length).fill(0);
  return {activity:Array(board.part.weights.n).fill(0), strain:zeros(), tag:zeros(),
    rest:rest?.slice()??zeros(), light:null, phase:seed*2.399963, expected:0,
    dose:0, cost:0, reserve:1, prediction:0, missing:0};
}

// One axial spring per compiled nearest-neighbour bond. This reduced material
// law retains longitudinal strain, without integrating 3-D node translations.
export function sense(board,s,{light,velocity,acceleration},dt=.1,cut={}){
  if(![light,...velocity,...acceleration,dt].every(Number.isFinite)||dt<=0) throw Error('Invalid sample');
  const {body,material:p,bonds,geometry:g}=board;
  const speed=Math.hypot(...velocity);
  const mismatch=clip((s.expected-speed-.012)/Math.max(.025,s.expected));
  s.dose=cut.modulation?0:Math.max(0,mismatch-(s.last??0)); s.last=mismatch;
  s.missing=s.missing*Math.exp(-dt/3)+s.dose*dt;
  const contrast=Math.tanh(4*(light-(s.light??light))/Math.max(5,s.light??light));
  s.light=light;
  const impact=Math.tanh(Math.hypot(...acceleration)*.25);
  const relax=Math.exp(-dt/body.recovery), fade=Math.exp(-dt/body.tag);
  const exchange=1-Math.exp(-dt*p.diffusion);
  const heat=Array(s.activity.length).fill(0), degree=heat.slice();
  for(let k=0;k<bonds.length;k++){
    const [i,j]=bonds[k];
    heat[i]+=s.strain[k]; heat[j]+=s.strain[k]; degree[i]++; degree[j]++;
  }
  let response=0;
  for(let k=0;k<bonds.length;k++){
    const [i,j,length]=bonds[k];
    const [x,y,z]=g.xyz[j], a=g.xyz[i];
    // Opposed receptors encode both polarities. Local orientation sets sensitivity.
    const lightAxis=(x-a[0])/length, motionAxis=(y-a[1])/length;
    const drive=clip(contrast*lightAxis+impact*motionAxis-.12);
    const around=.5*(heat[i]/degree[i]+heat[j]/degree[j]);
    const strain=s.strain[k]=relax*(s.strain[k]+exchange*(around-s.strain[k]))+p.contraction*drive;
    if(!cut.freeze){
      const excess=Math.max(0,s.tag[k]-p.yield_strain);
      s.rest[k]=Math.min(.06,s.rest[k]+p.plasticity*dt*s.dose*excess);
    }
    s.tag[k]=Math.max(s.tag[k]*fade,p.contraction*drive);
    // Retained shortening changes transmission at this bond on reactivation.
    response+=strain*s.rest[k];
  }
  s.prediction=1-Math.exp(-800*response/bonds.length);
  s.phase+=dt*(.35+impact);
  const unit=[Math.cos(s.phase),Math.sin(s.phase)];
  const tonic=unit.map(v=>cut.drive?0:v*body.drive);
  const recruited=unit.map(v=>v*s.prediction*.65*s.reserve);
  let arrow;
  for(let t=0;t<2;t++){
    const result=field(board.part,s.activity,tonic,recruited);
    s.activity=result.next; arrow=result.arrow;
  }
  const effort=cut.motor?0:Math.min(.65,Math.hypot(...arrow));
  s.expected+=(effort-s.expected)*(1-Math.exp(-dt/.21));
  s.cost+=dt*effort;
  s.reserve=clip(s.reserve+dt*(.6*(1-s.reserve)-effort*.5));
  return {speed:effort,heading:Math.atan2(arrow[1],arrow[0])};
}
