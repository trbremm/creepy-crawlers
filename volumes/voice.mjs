// Damped elastic lattice. Signed displacement and velocity live at sites.
// Edge fatigue is a local second moment of differential displacement.
export function tissue(g,saved){
  const [nx,ny,nz]=g.shape,n=nx*ny*nz;
  const zeros=m=>Array(m).fill(0);
  const s=saved===undefined?{x:zeros(n),v:zeros(n),load:zeros(g.edges.length)}:structuredClone(saved);
  for(const [key,m] of [['x',n],['v',n],['load',g.edges.length]])
    if(!Array.isArray(s?.[key])||s[key].length!==m||
       !s[key].every(x=>Number.isFinite(x)&&(key!=='load'||x>=0)))
      throw Error('bad voice checkpoint');
  if(g.strain && s.load.some((v,i)=>v!==0 && (v!==1 || !g.edges[i][3])))
    throw Error('bad strain seam');
  if(g.precision && s.load.some((v,i)=>g.edges[i][3] ?
    v>1 || Math.abs((2*v-1)*g.precision-Math.round((2*v-1)*g.precision))>1e-8 : v!==0))
    throw Error('bad paired contact')
  if(!g.precision && g.contact && s.load.some((v,i)=>v!==0 && (![.5,1].includes(v) || !g.edges[i][3])))
    throw Error('bad contact state');
  function channel(fields,count){
    if(fields===undefined)return null;
    if(!Array.isArray(fields)||fields.length!==count||!Number.isInteger(fields[0])||
       fields[0]<0||fields[0]>7||fields.slice(1).some(x=>x!==0&&x!==1))
      throw Error('invalid channel');
    return count===5&&!fields.slice(1).some(Boolean)?null:fields[0];
  }
  function step(ports,cut={}){
    const heard=channel(ports.message,1),own=channel(ports.applied_ir,5);
    if(heard!==null&&!cut.deaf)s.v[g.inputs[heard]]+=1;
    if(own!==null&&!cut.noCopy)s.v[g.inputs[own]]-=g.copy;
    const f=zeros(n);
    for(let sub=0;sub<g.substeps;sub++){
      for(let j=0;j<n;j++)f[j]=-g.restore*s.x[j];
      for(let k=0;k<g.edges.length;k++){
        const [a,b,axial,middle]=g.edges[k];
        if(cut.split&&(g.second?g.edges[k][4]:middle))continue;
        const d=s.x[b]-s.x[a];
        // For strain founders only, load is a contact bit. A permanent
        // half-spring remains when the parallel half is absent.
        let strength=1;
        if(g.strain && middle){
          if(!cut.hold){
            const r=g.strain;
            const threshold=s.load[k]?r.off:(cut.request?r.request:r.on);
            s.load[k]=+(Math.abs(d)>=threshold);
          }
          strength=(1+s.load[k])/2;
        }
        if(g.contact && middle){
          if(!cut.hold)s.load[k]=g.contact(d,s.load[k],!!cut.request,k);
          strength=s.load[k];
        }
        const pull=strength*(axial?g.axial:g.lateral)*d/(1+g.fatigue*s.load[k]);
        f[a]+=pull;
        f[b]-=pull;
        if(!cut.freeze&&!cut.noWrite)s.load[k]+=g.plasticity*(d*d-s.load[k]);
      }
      for(let j=0;j<n;j++){
        s.v[j]=g.damping*s.v[j]+f[j];
        s.x[j]+=s.v[j];
      }
    }
    return g.ports.map(([a,b])=>g.coupling*Math.tanh(s.x[a]-s.x[b]));
  }
  // Repeated isolated impulses from rest, with a direct displacement readout.
  // Keep the normal step and spring dynamics, avoiding a checkpoint per pulse.
  function pulse(inputs, values, outputs, cut={}) {
    s.x.fill(0); s.v.fill(0); s.load.fill(0);
    inputs.forEach((site,i)=>{ s.v[site]=values[i]; });
    step({},cut);
    return outputs.map(site=>s.x[site]);
  }
  return {step,pulse,displacement:sites=>sites.map(i=>s.x[i]),save:()=>structuredClone(s)};
}

export function develop(board,saved,body){
  const {voice:old,...base}=saved??{};
  if(saved&&!old)throw Error('missing voice state');
  const g=board.voice,organ=tissue(g,old);
  let core=body(board,saved?base:undefined);
  return {
    save:()=>({...core.save(),voice:organ.save()}),
    sense(packet,cut={}){
      const ports={...packet.ports};
      if(cut.sensor)delete ports[cut.sensor];
      const strain=organ.step(ports,cut);
      // The old scalar receptor cannot bypass a severed organ.
      delete ports.message;
      if(!cut.unplug&&strain.some(x=>x!==0)){
        const before=core.save();
        g.ports.forEach(([a,b,plus,minus],i)=>{
          before.bend[plus]+=strain[i]/2;
          before.bend[minus]-=strain[i]/2;
        });
        core=body(board,before);
      }
      const result=core.sense({...packet,ports},cut);
      return {...result,voice:strain};
    }
  };
}
