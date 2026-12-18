// Identical axons emit signed fluctuations and carry a private copy.
// Smoothed local changes accumulate on delayed contacts. No world labels.
function sign(cell){
  let x=cell.rng=(cell.rng+0x9e3779b9)>>>0;
  x=Math.imul(x^(x>>>16),0x21f0aaad);
  x=Math.imul(x^(x>>>15),0x735a2d97);
  return ((x^(x>>>15))>>>31)?1:-1;
}
export function growStep(o,v,baseline,copy="now"){
  const {age,cells,gain,depth,trace,total}=o;
  if(age){
    const energy=total.reduce((s,x)=>s+x*x,0);
    for(let i=0;i<cells.length;i++){
      const c=cells[i],y=(v[i]-c.before)/gain;
      let predicted=0,raw=0,full=0;
      for(let j=0;j<trace.length;j++){
        predicted+=c.contacts[j].weight*trace[j];
        raw+=c.contacts[j].direct*trace[j];
        full+=c.contacts[j].combined*total[j];
      }
      const residual=y-predicted;
      const rate=1/(trace.length+age*.5);
      for(let j=0;j<trace.length;j++){
        const w=c.contacts[j];
        w.correlation+=(trace[j]*y-w.correlation)/age;
        w.weight+=rate*trace[j]*residual;
        w.direct+=rate*trace[j]*(v[i]/gain-raw);
        w.combined+=total[j]*(v[i]/gain-full)/(energy+age*.5);
      }
    }
  }
  trace.copyWithin(8,0,8*(depth-1));
  total.copyWithin(8,0,8*(depth-1));
  o.age++;
  return cells.map((c,i)=>{
    c.before=v[i];
    const firing=sign(c);
    trace[i]=copy==='cut'?0:copy==='late'?(c.prev??0):firing;
    c.prev=firing;
    total[i]=copy==='cut'?0:trace[i]+baseline[i]/gain;
    return gain*firing;
  });
}
// Sum predicted velocity increments up to each requested horizon.
export function effect(o,u,h,key='weight'){
  return o.cells.map(c=>{
    let y=0;
    const start=key==="direct"||key==="combined"?h-1:0;
    for(let k=start;k<h;k++)for(let j=0;j<u.length;j++)y+=c.contacts[k*8+j][key]*u[j];
    return y;
  });
}

// Reciprocal projection of signed needs, with divisive motor normalization.
// No absolute arm positions, hardwired transfer signs or inverse solver.
export function recruit(o,need,open,lags=null){
  const drive=open.map((available,j)=>available?
    o.cells.reduce((sum,c,i)=>sum+c.contacts[(lags?lags[j]*8:0)+j].weight*need[i],0):0);
  const norm=Math.hypot(...drive);
  return drive.map(x=>norm?o.budget*x/norm:0);
}

// Buffer the local outcome while motor copies travel independently.
// Only arrival samples enter the contact traces. No channel delays enter here.
export function issue(o,v){
  o.buffer.unshift(v);
  const old=o.buffer.length>o.memory?o.buffer.pop():Array(v.length).fill(0);
  return growStep(o,old,Array(v.length).fill(0),'cut');
}
export function receive(o,arriving){
  for(let j=0;j<arriving.length;j++)o.trace[j]=arriving[j]/o.gain;
}
export function taps(o){
  return o.cells.map((_,j)=>{
    let best=-1,lag=0;
    for(let k=0;k<=o.memory;k++){
      const drive=o.cells.reduce((s,c)=>s+c.contacts[k*8+j].direct**2,0);
      if(drive>best){best=drive;lag=k;}
    }
    return lag;
  });
}
