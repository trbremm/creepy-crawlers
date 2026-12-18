// The same smoothing rule on every path. Preserve the joints.
export function grounds(graph,shift=0){
  const unit=32, w=unit*(3+Math.max(...graph.xy.map(p=>p[0]))),
    h=unit*(3+Math.max(...graph.xy.map(p=>p[1]))),n=w*h;
  const stroke=new Uint8Array(n);
  for(const path of graph.paths){
    let pts=path.map(i=>{
      const [x,y]=graph.xy[i];
      return [(x+1)*unit,(y+1)*unit];
    });
    for(let k=0;k<6;k++)pts=pts.map((p,j)=>!j||j===pts.length-1?p:
      p.map((a,i)=>.5*a+.25*(pts[j-1][i]+pts[j+1][i])));
    // Experimental edit on Comet only. Endpoints remain fixed.
    if(path.includes(35))pts.forEach((p,j)=>p[0]+=shift*Math.sin(Math.PI*j/(pts.length-1))**2);
    for(let j=1;j<pts.length;j++){
      const [x,y]=pts[j-1],[u,v]=pts[j];
      for(let t=0;t<=128;t++)stroke[Math.round(y+(v-y)*t/128)*w+Math.round(x+(u-x)*t/128)]=1;
    }
  }
  return regions(stroke,w,h);
}

export function regions(stroke,w,h){
  const n=w*h,labels=new Int32Array(n);
  const cells=[],queue=new Int32Array(n);
  for(let i=0;i<n;i++)if(!stroke[i]&&!labels[i]){
    const id=cells.length+1;
    let size=1;
    queue[0]=i;labels[i]=id;
    for(let j=0;j<size;j++){
      const p=queue[j];
      for(const q of [p-w,p-1,p+1,p+w])if(q>=0&&q<n&&!labels[q]&&!stroke[q]){
        queue[size++]=q;labels[q]=id;
      }
    }
    cells.push(queue.slice(0,size));
  }
  // Chamfer distance to the nearest vein, in thirds of a pixel.
  const d=new Float32Array(n).fill(1e5);
  for(let i=0;i<n;i++)if(stroke[i])d[i]=0;
  for(let i=w+1;i<n-w-1;i++)d[i]=Math.min(d[i],d[i-1]+3,d[i-w]+3,d[i-w-1]+4,d[i-w+1]+4);
  for(let i=n-w-2;i>w;i--)d[i]=Math.min(d[i],d[i+1]+3,d[i+w]+3,d[i+w-1]+4);
  for(let i=0;i<n;i++)d[i]/=3;
  const fields=[];
  for(const ids of cells.slice(1)){
    if(ids.length<40)continue;
    let radius=0,x=0,y=0,total=0;
    for(const i of ids)radius=Math.max(radius,d[i]);
    for(const i of ids){
      const weight=(d[i]/radius)**6;
      total+=weight;x+=i%w*weight;y+=Math.floor(i/w)*weight;
    }
    x/=total;y/=total;
    // A concave region can put the weighted mean in another cell.
    if(labels[Math.round(y)*w+Math.round(x)]!==labels[ids[0]]){
      const peak=ids.reduce((a,b)=>d[b]>d[a]?b:a);
      x=peak%w;y=Math.floor(peak/w);
    }
    fields.push({ids,x,y,radius});
  }
  return {w,h,n,stroke,d,labels,fields};
}
