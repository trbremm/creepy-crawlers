// Four-neighbour graph of bare paper. Stroke decisions never see the grader.
export function pockets(ink,w){
  const n=ink.length, seen=ink.slice(), queue=new Int32Array(n),cells=[];
  for(let i=0;i<n;i++)if(!seen[i]){
    queue[0]=i;seen[i]=1;
    let size=1,x=0,y=0,outside=false;
    for(let k=0;k<size;k++){
      const p=queue[k],u=p%w,v=Math.floor(p/w);
      if(!u||u===w-1||p<w||p>=n-w){outside=true;continue;}
      x+=u;y+=v;
      for(const q of [p-w,p+1,p+w,p-1])if(!seen[q]){
        queue[size++]=q;seen[q]=1;
      }
    }
    if(!outside&&size>=12)cells.push({ids:queue.slice(0,size),x:x/size,y:y/size});
  }
  return cells;
}

export function clearance(ink,w){
  const d=new Int32Array(ink.length);
  for(let i=w+1;i<d.length-w-1;i++)if(!ink[i])
    d[i]=Math.min(d[i-1]+3,d[i-w]+3,d[i-w-1]+4,d[i-w+1]+4);
  for(let i=d.length-w-2;i>w;i--)if(!ink[i])
    d[i]=Math.min(d[i],d[i+1]+3,d[i+w]+3,d[i+w+1]+4,d[i+w-1]+4);
  return d;
}

export function propose(ink,w,role,phase,contact,fork=false,guide=null,thin=false){
  const cells=pockets(ink,w),d=clearance(ink,w);
  let value=-Infinity,at,region;
  for(const {ids,x,y} of cells){
    let best=-Infinity,center=0;
    for(const i of ids){
      const offset=Math.hypot(i%w-x,Math.floor(i/w)-y);
      const score=d[i]-(role==="D"?4:.25)*offset;
      if(score>best){best=score;center=i;}
    }
    const rank=role==="D"?ids.length:d[center]+Math.sqrt(ids.length)*.12;
    if(rank>value){value=rank;at=center;region=ids;}
  }
  if(at===undefined)throw Error("no closed pocket");
  const x=at%w,y=Math.floor(at/w);
  function ray(angle,sign){
    const u=Math.cos(angle)*sign,v=Math.sin(angle)*sign;
    let previous=y*w+x;
    for(let t=1;t<(thin?ink.length/w+w:w);t++){
      const i=Math.round(y+t*v)*w+Math.round(x+t*u);
      if(ink[i])return t;
      // A diagonal step across a four-connected paper pocket must
      // test the two edge neighbours before leaving its component.
      if(thin&&Math.abs(i-previous)>1&&Math.abs(i-previous)!==w){
        const dx=i%w-previous%w;
        if(ink[previous+dx]||ink[i-dx])return t;
      }
      previous=i;
    }
    throw Error("escaped contour");
  }
  let best=Infinity,proposal;
  if(fork){
    const options=[];
    for(let j=0;j<8;j++){
      const a=phase+j*Math.PI/12;
      const rays=[0,1,2].map(k=>ray(a+k*2*Math.PI/3,1));
      const [l,r,s]=rays;
      const [sum,diff]=role==="D"?[l+r,l-r]:contact(l,r);
      const cost=role==="D"?sum+s+.4*(Math.max(...rays)-Math.min(...rays)):
        Math.abs(diff)+Math.abs(sum-Math.SQRT2*s)+.25*sum;
      options.push({x,y,a,rays,role,cost});
      if(cost<best){best=cost;proposal={x,y,a,rays,role};}
    }
    if(guide)return guide(options,region,d,w);
    return proposal;
  }
  for(let j=0;j<8;j++){
    const a=phase+j*Math.PI/8,l=ray(a,-1),r=ray(a,1);
    // DaVinci cuts across the narrow axis. Escher uses two signed
    // gap signals to favour balanced sweeps close to its nib angle.
    const [sum,diff]=role==="D"?[l+r,l-r]:contact(l,r);
    const cost=role==="D"?sum+.22*Math.abs(diff):
      Math.abs(diff)+.28*sum+Math.abs(Math.sin(a+.76))*d[at]*.3;
    if(cost<best){
      best=cost;proposal={x,y,a,l,r,role};
    }
  }
  return proposal;
}
