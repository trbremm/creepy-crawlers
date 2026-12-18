// Autonomous excitable field on Voice's 3D adjacency. A motor contact
// transmits an upward crossing, never a clock or scheduled action.
export function active({mesh,g,sites},seed,saved){
  const n=mesh.shape.reduce((a,b)=>a*b);
  let z=seed;
  function noise(){
    z=(Math.imul(z,1664525)+1013904223)>>>0;
    return z/2147483648-1;
  }
  const field=f=>Array.from({length:n},f);
  const s=structuredClone(saved??{x:field(noise),y:field(noise),
    bias:field(()=>g.bias+g.variation*noise())});
  function step(sense){
    const d=field(()=>0);
    for(const [a,b] of mesh.edges){
      const v=g.coupling*(s.x[b]-s.x[a]);
      d[a]+=v;d[b]-=v;
    }
    sense.forEach((v,i)=>d[sites[i]]+=g.feedback*Math.tanh(v));
    const prior=mesh.inputs.map(i=>s.x[i]);
    for(let i=0;i<n;i++){
      const x=s.x[i],y=s.y[i];
      s.x[i]+=g.dt*(x-x*x*x/3-y+s.bias[i]+d[i]);
      s.y[i]+=g.dt*.08*(x+.7-.8*y);
    }
    return mesh.inputs.map((i,k)=>prior[k]<=0&&s.x[i]>0?g.impulse:0);
  }
  return {step,save:()=>structuredClone(s)};
}

// Self-supervised prediction of displacement, with no event teaching.
// The present movement can affect the next frame one layer inward.
export function reader(g,copy,saved){
  const {depth,reg}=g.parent.surface;
  const short=copy==='short';
  const n=short?2*depth+1:depth*(copy?3:2),zeros=()=>Array(n).fill(0);
  const s=structuredClone(saved??{history:Array.from({length:8},zeros),w:zeros(),
    P:zeros().map((_,i)=>zeros().map((_,j)=>i===j?1/reg:0))});
  const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
  function step(sense,motor,learn){
    if(sense.length!==16||motor.length!==8||![...sense,...motor].every(Number.isFinite))
      throw Error('bad receptor frame');
    const residual=s.history.map((a,k)=>sense[k]-dot(s.w,a));
    const events=[];
    for(let k=0;k<8;k++){
      const a=s.history[k];
      if(residual[k]>g.threshold)events.push(k);
      if(learn){
        const u=s.P.map(row=>dot(row,a)),d=1+dot(u,a),e=sense[k]-dot(s.w,a);
        for(let i=0;i<n;i++){
          s.w[i]+=u[i]*e/d;
          for(let j=0;j<n;j++)s.P[i][j]-=u[i]*u[j]/d;
        }
      }
      if(short)a.pop();
      if(copy&&!short)a.unshift(motor[k]);
      a.unshift(sense[k],sense[k+8]);
      a.length=n-(short?1:0);
      if(short)a.push(motor[k]);
    }
    return {events,residual};
  }
  return {step,save:()=>structuredClone(s)};
}
