// Eight populations along the distal ring. No stimulus, elapsed tick, count
// or event marker reaches this interface, including during practice.
const zeros=n=>Array(n).fill(0);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const sites=f=>Array.from({length:8},(_,k)=>f(k));
const near=(x,k)=>(x[(k+7)%8]+x[(k+1)%8])*.5;
const spatial=x=>sites(k=>[x[k],near(x,k)]);

// Local, shared ridge contacts, trained by accumulating correlations.
function fit(n,lambda){
  const m=Array.from({length:n},(_,i)=>{const a=zeros(n+1);a[i]=lambda;return a;});
  function observe(x,y){
    for(let i=0;i<n;i++){
      const row=m[i],v=x[i];
      if(!v)continue;
      for(let j=0;j<n;j++)row[j]+=v*x[j];
      row[n]+=v*y;
    }
  }
  function solve(){
    for(let i=0;i<n;i++){
      const p=m[i][i];
      for(let j=i;j<=n;j++)m[i][j]/=p;
      for(let k=0;k<n;k++)if(k!==i){
        const c=m[k][i];
        for(let j=i;j<=n;j++)m[k][j]-=c*m[i][j];
      }
    }
    return m.map(a=>a[n]);
  }
  return {observe,solve};
}

function traces(g,forecast,multi,saved,scramble){
  const s=saved??{past:sites(()=>zeros(2*g.forecastDepth)),
    recent:sites(()=>zeros(2*g.span)),pools:sites(()=>zeros(g.rates.length))};
  function step(x){
    const r=spatial(x);
    const residual=sites(k=>x[k]-(forecast?dot(forecast,s.past[k]):0));
    const pair=spatial(residual);
    return sites(k=>{
      s.past[k].unshift(...r[k]);s.past[k].length=2*g.forecastDepth;
      if(!multi)return pair[k];
      const a=s.recent[k];
      a.unshift(...pair[k]);a.length=2*g.span;
      const pools=s.pools[k];
      for(let j=0;j<g.rates.length;j++)pools[j]+=g.rates[j]*(residual[k]-pools[j]);
      const u=a.concat(pools);
      if(scramble)for(let j=2;j<2*g.span;j++)u[j]=a[2*(g.span-(j>>1))+(j%2)];
      return u;
    });
  }
  return {step,save:()=>structuredClone(s)};
}

// The sensory reflex always registers a frame, including on quiet ticks.
// Each band rotates and exchanges quadratures with its two neighbours.
function waves(g,saved){
  let state=saved??g.periods.map(()=>sites(()=>[0,0]));
  const rotations=g.periods.map(p=>[Math.cos(2*Math.PI/p),Math.sin(2*Math.PI/p)]);
  function step(x){
    state=state.map((ring,j)=>sites(k=>{
      const [c,s]=rotations[j],a=g.coupling;
      const [u,v]=ring[k].map((z,i)=>g.retention[j]*((1-a)*z+
        a*.5*(ring[(k+1)%8][i]+ring[(k+7)%8][i])));
      return [c*u-s*v+x[k],s*u+c*v];
    }));
    return sites(k=>state.map(r=>Math.atan2(r[k][1],r[k][0])));
  }
  return {step,save:()=>structuredClone(state)};
}

export function learn(g,frames){
  const past=sites(()=>zeros(2*g.forecastDepth));
  const ar=fit(2*g.forecastDepth,g.ridge);
  for(const x of frames){
    const pairs=spatial(x);
    past.forEach((v,k)=>{
      ar.observe(v,x[k]);v.unshift(...pairs[k]);v.length=2*g.forecastDepth;
    });
  }
  const forecast=ar.solve(),banks={},rings=waves(g);
  const phases=g.periods.map(()=>[0,0]);
  let prev=null;
  for(let i=0;i<frames.length;i++){
    if(i>1)prev.forEach((angles,k)=>{
      const z=frames[i-1][k];
      if(z<-g.landmark&&z<frames[i-2][k]&&z<=frames[i][k])
        angles.forEach((a,j)=>{phases[j][0]+=Math.cos(a);phases[j][1]+=Math.sin(a);});
    });
    prev=rings.step(frames[i]);
  }
  const reference=phases.map(([u,v])=>Math.atan2(v,u));
  let marks=0;
  for(const name of ['ordinary','multiple','forecast','both']){
    const multi=['multiple','both'].includes(name);
    const coefficients=['forecast','both'].includes(name)?forecast:null;
    const field=traces(g,coefficients,multi);
    const contacts=fit(multi?2*g.span+g.rates.length:2,g.ridge);
    let rows=null,prev=zeros(8),before=zeros(8);
    for(const x of frames){
      // One-step retrospective plasticity keyed to a large local trough.
      // The landmark detector is supplied. Its sign and size are apparatus specific.
      if(rows)rows.forEach((u,k)=>{
        const mark=+(prev[k]<-g.landmark&&prev[k]<before[k]&&prev[k]<=x[k]);
        if(name==='ordinary')marks+=mark;
        contacts.observe(u,mark);
      });
      rows=field.step(x);before=prev;prev=x;
    }
    const w=contacts.solve();
    const calibration=traces(g,coefficients,multi);
    let peak=0;
    for(const x of frames)for(const u of calibration.step(x))peak=Math.max(peak,dot(w,u));
    if(!(peak>0))throw Error('Missing local practice signal');
    banks[name]={multi,forecast:coefficients,w:w.map(v=>v/peak),reference};
  }
  return {banks,marks};
}

export function develop(g,bank,mode,saved){
  const field=traces(g,bank.forecast,bank.multi,saved?.field,mode==='scramble');
  const rescue=['reflex','misaligned','admit'].includes(mode);
  const synced=rescue||['sync','rotated','shifted'].includes(mode);
  const rings=synced?waves(g,saved?.waves):null;
  const s=saved?.state??{last:zeros(8),older:zeros(8),pressure:zeros(8),gain:zeros(8).fill(1),
                         trace:zeros(8),memory:zeros(8),reflex:zeros(8),alignment:zeros(8)};
  function step(x,donor){
    s.reflex=x.slice();
    const angles=rings?.step(s.reflex);
    const rows=field.step(s.reflex),events=[],weak=[];
    let activity=0;
    const gain=s.gain.slice();
    const drive=rows.map((row,k)=>dot(row,bank.w));
    const feedback=s.trace;
    const next=sites(k=>{
      // Small-signal recurrence at rest is .975. Extra activity increases damping.
      const old=feedback[k],mix=.9*old+.1*near(feedback,k);
      return Math.tanh((g.rest-g.pressure*s.pressure[k])*mix+Math.max(0,drive[k]));
    });
    for(let k=0;k<8;k++){
      let scale=donor?donor[k]:mode==='adaptive'?gain[k]:1;
      let coherence=0;
      if(synced){
        const relative=angles[k].map((a,j)=>a-bank.reference[j]+
          (mode==='shifted'||mode==='misaligned'?2*Math.PI*j/3:mode==='rotated'?1.1:0));
        coherence=Math.hypot(relative.reduce((v,a)=>v+Math.cos(a),0),
                                  relative.reduce((v,a)=>v+Math.sin(a),0))/relative.length;
        if(!rescue)scale=.35+.75*coherence;
      }
      const z=drive[k]*scale;
      const prior=s.last[k];
      const peak=prior>s.older[k]&&prior>=z;
      const candidate=rescue&&peak&&prior>g.weak&&prior<=g.threshold;
      const accept=candidate&&(mode==='admit'||s.alignment[k]>g.coherence);
      if(candidate)weak.push([k,prior,s.alignment[k],accept]);
      if((prior>g.threshold&&peak)||accept){
        events.push(k);
        s.memory[k]=1;
      }
      s.memory[k]*=.98;
      s.alignment[k]=coherence;
      s.older[k]=prior;s.last[k]=z;
      s.pressure[k]+=g.leak*(next[k]-s.pressure[k]);
      s.gain[k]=Math.max(g.floor,Math.min(g.ceiling,1+g.pressure*(g.target-s.pressure[k])));
      activity+=z*z+next[k]*next[k];
    }
    s.trace=next;
    return {events,activity,gain,weak};
  }
  return {step,save:()=>({field:field.save(),state:structuredClone(s),waves:rings?.save()??null})};
}
