// The volume receives raw joint speeds only on open apertures.
// Each sensory terminal cancels constant, linear and quadratic trends.
export function sense(trace){
  const n=trace.length;
  return 1000*(trace[n-1]-3*trace[n-2]+3*trace[n-3]-trace[n-4]);
}
function draw(o){
  o.rng=(Math.imul(o.rng,1664525)+1013904223)>>>0;
  return o.rng/4294967296;
}
function loss(o,c,j,x){
  const t=c.contacts[j];
  return (x-t.mean)**2/(o.floor**2+t.sum/Math.max(1,t.n-1));
}
function compete(d){
  return d.map((_,j)=>j).sort((a,b)=>d[a]-d[b]);
}
export function question(o,x,price,school){
  if(o.cells[0].fields)return forecast(o,x,price,school);
  const d=o.cells.map(c=>loss(o,c,0,x[0])+loss(o,c,1,x[1]));
  const [first,rival]=compete(d);
  const overlap=2/(1+Math.exp((d[rival]-d[first])/2));
  const values=o.cells[first].overlaps[rival].map(t=>t.bias+t.slope*overlap-price);
  let ask=compete([0,...values.map(v=>-v)])[0]-1;
  if(school&&draw(o)<o.explore)ask=Math.floor(draw(o)*2);
  return {x,d,first,rival,overlap,values,ask};
}
export function answer(o,q,reading){
  if(q.ask===-1)return q.first;
  if(q.pred)return compete(q.pred[q.ask].map(([m,v],i)=>q.d[i]+penalty(reading-m,v)))[0];
  return compete(o.cells.map((c,i)=>q.d[i]+loss(o,c,q.ask+2,reading)))[0];
}
// Environmental source is revealed only after report. The chosen aperture
// learns the change in correctness relative to its own tentative answer.
export function teach(o,q,reading,report,label){
  const c=o.cells[label];
  if(c.fields){
    connect(c.fields[0],q.x);
    if(q.ask>=0)connect(c.fields[1+q.ask],[...q.x,reading]);
    return;
  }
  const inputs=q.x.map((v,j)=>[j,v]);
  if(q.ask>=0){
    inputs.push([q.ask+2,reading]);
    const t=o.cells[q.first].overlaps[q.rival][q.ask];
    const gain=Number(report===label)-Number(q.first===label);
    const err=gain-t.bias-t.slope*q.overlap;
    const step=err/(1+t.n++*.08)/(1+q.overlap**2);
    t.bias+=step;t.slope+=step*q.overlap;
  }
  for(const [j,v] of inputs){
    const t=c.contacts[j],a=v-t.mean;
    t.mean+=a/++t.n;
    t.sum+=a*(v-t.mean);
  }
}

// Online coactivation for the two inputs and each purchased third input.
function connect(f,x){
  const delta=x.map((v,i)=>v-f.m[i]);
  ++f.n;
  delta.forEach((v,i)=>f.m[i]+=v/f.n);
  f.s.forEach((row,i)=>x.forEach((v,j)=>row[j]+=delta[i]*(v-f.m[j])));
}
const penalty=(z,v)=>z*z/v+Math.log(v);
function field(f,x,floor){
  const v=(i,j)=>f.s[i][j]/Math.max(1,f.n-1)+(i===j?floor**2:0);
  const a=v(0,0),b=v(0,1),c=v(1,1),det=a*c-b*b;
  const u=x[0]-f.m[0],w=x[1]-f.m[1];
  const p=(u*c-w*b)/det,q=(w*a-u*b)/det;
  if(f.m.length===2)return p*u+q*w+Math.log(det);
  const h=v(0,2),k=v(1,2);
  return [f.m[2]+h*p+k*q,v(2,2)-(h*h*c-2*h*k*b+k*k*a)/det];
}
// Each answer spreads its present activity across possible future readings.
// Sum the local winners. A reply is valuable only where the winner changes.
function forecast(o,x,price,school){
  const d=o.cells.map(c=>field(c.fields[0],x,o.floor));
  const [first,rival]=compete(d);
  const mass=d.map(v=>Math.exp((d[first]-v)/2));
  const total=mass.reduce((a,b)=>a+b);
  const pred=[1,2].map(j=>o.cells.map(c=>field(c.fields[j],x,o.floor)));
  const values=pred.map((bank,port)=>{
    if(o.compact){
      const [m,v]=bank[first],[n,w]=bank[rival];
      const gap=Math.abs(m-n)/Math.sqrt((v+w)/2);
      if(gap<1e-8)return -price;
      const threshold=(d[rival]-d[first])/(2*gap);
      // Approximate normal CDF. Gain is rival rescues minus leader losses.
      const cdf=z=>.5+.5*Math.tanh(Math.sqrt(2/Math.PI)*(z+.044715*z**3));
      return (mass[rival]*cdf(gap/2-threshold)-cdf(-gap/2-threshold))/total-price;
    }
    const peaks=new Float64Array(160);
    bank.forEach(([m,v],i)=>{
      const bins=peaks.map((_,j)=>-((2*j-(o.bridge&&!(port===1&&o.mixed)?160:0)-m)**2)/(2*v));
      const max=Math.max(...bins);
      const weights=bins.map(z=>Math.exp(z-max));
      const sum=weights.reduce((a,b)=>a+b);
      weights.forEach((w,j)=>peaks[j]=Math.max(peaks[j],mass[i]*w/sum));
    });
    return (peaks.reduce((a,b)=>a+b)-1)/total-price;
  });
  let ask=compete([0,...values.map(v=>-v)])[0]-1;
  if(school&&draw(o)<o.explore)ask=Math.floor(draw(o)*2);
  return {x,d,first,rival,overlap:2*mass[rival]/(1+mass[rival]),values,ask,pred};
}

export function sample(v,j,ports,bridge,ratio){
  if(ports.length===5&&j===1)return v[ports[4]];
  if(!bridge)return v[ports[j+2]];
  const a=v[ports[2+j*2]],b=v[ports[3+j*2]];
  return ratio?[a,b]:a-b;
}
export function reply(samples,ratio){
  if(!ratio)return sense(samples);
  const a=sense(samples.map(x=>x[0])),b=sense(samples.map(x=>x[1]));
  return 150*(a-b)/(Math.abs(a)+Math.abs(b)+1);
}
