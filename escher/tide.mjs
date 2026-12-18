// Competing arrival times. No motif images or per-region drawing commands.
export function tides(g,kind="wave"){
  const {w,n,d,fields}=g, value=new Float32Array(n),phase=new Float32Array(n);
  for(const {ids,x,y,radius} of fields){
    for(const i of ids){
      const dx=i%w-x,dy=Math.floor(i/w)-y;
      const r=Math.hypot(dx,dy),u=r/(r+d[i]);
      const a=Math.atan2(dy,dx);
      const q=2*Math.PI*u;
      const bands=Math.cos(q*2.35)+.55*Math.cos(q*4.7);
      const angle=Math.round(radius*.82)*a;
      const grain=Math.cos(angle+3*u+.85*Math.sin(5*a+q));
      phase[i]=u;
      if(kind==="flow"){
        const D=Math.hypot(i%w-32,Math.floor(i/w)-340);
        const outer=Math.cos(D*.047-.6*q+1.5);
        const round=Math.min(1,Math.max(0,(radius*Math.sqrt(Math.PI/ids.length)-.5)*3));
        const wave=1.6*Math.cos(q*2.15)+.85*Math.cos(q*4.3)+1.4*Math.cos(q);
        const soft=.45*Math.cos(2.4*q)+.55*Math.cos(q*5.2);
        value[i]=.74*outer+round*wave*.65+(1-round)*soft+
          (.35+u*.88)*grain+.36*Math.cos(2*angle-7*u)+.2*Math.sin(q*7);
        continue;
      }
      value[i]=kind==="bare"?0:kind==="wave"?bands:
        bands+(.22+u*.88)*grain+.22*Math.cos(2*angle-7*u);
    }
  }
  return {value,phase};
}

export function printTide(g,pattern,budget,adaptive=true){
  const {n,d}=g;
  if(!Number.isInteger(budget)||budget<1||budget>n)throw Error("bad budget");
  const ratio=adaptive?Math.min(1,budget/(4*g.stroke.reduce((s,v)=>s+v,0))):1;
  const rank=new Uint16Array(n),hist=new Int32Array(65536);
  for(let i=0;i<n;i++){
    const v=pattern.value[i];
    const p=d[i]<1.6*ratio?65535:Math.max(0,Math.min(65534,12000+29000*ratio*Math.exp(-d[i]/(3*ratio))+14000*v));
    rank[i]=p;hist[rank[i]]++;
  }
  let cut=65535;
  while(hist[cut]<budget)budget-=hist[cut--];
  const ink=new Uint8Array(n);
  for(let i=0;i<n;i++)if(rank[i]>cut||rank[i]===cut&&budget-->0)ink[i]=1;
  return ink;
}

// Two coupled scalar fields on paper. Zero flux at ink boundaries.
// These are simulated numbers with a local update, no material process.
export function* developTide(g,pattern,steps=400){
  const {w,n,d,fields}=g;
  let u=new Float32Array(n).fill(1),v=new Float32Array(n);
  let a=u.slice(),b=v.slice();
  const ids=new Int32Array(n);
  let count=0;
  for(const face of fields)for(const i of face.ids){
    ids[count++]=i;
    if(pattern.value[i]>1.45){u[i]=.47;v[i]=.31;}
  }
  const neighbor=new Int32Array(count*4);
  for(let j=0;j<count;j++){
    const i=ids[j];
    let k=j*4;
    for(const p of [i-1,i+1,i-w,i+w])neighbor[k++]=d[p]?p:i;
  }
  for(let t=0;t<steps;t++){
    for(let j=0;j<count;j++){
      const i=ids[j],k=j*4;
      const l=neighbor[k],r=neighbor[k+1],top=neighbor[k+2],bottom=neighbor[k+3];
      const x=u[i],y=v[i],z=x*y*y,f=.033+.01*pattern.phase[i];
      a[i]=x+.17*(u[l]+u[r]+u[top]+u[bottom]-4*x)-z+f*(1-x);
      b[i]=y+.083*(v[l]+v[r]+v[top]+v[bottom]-4*y)+z-(f+.061)*y;
    }
    [a,u]=[u,a];[b,v]=[v,b];
    if(t%32===31)yield t+1;
  }
  const value=new Float32Array(n);
  for(let i=0;i<n;i++)value[i]=pattern.value[i]*.32+v[i]*5;
  return {...pattern,value,pigment:v};
}

export function spread(g,pattern,steps=400){
  const sim=developTide(g,pattern,steps);
  let frame=sim.next();
  while(!frame.done)frame=sim.next();
  return frame.value;
}
