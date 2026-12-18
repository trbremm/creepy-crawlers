// A 4D spring graph. voice.tissue uses the product of its three storage
// strides, while the actual adjacency here has four independent axes.
import {tissue} from './voice.mjs';

export function develop({gene:g,material:m}, saved, mode="live", spatial=null) {
  const [nx,ny,nc,depth]=g.shape, n=nx*ny*nc, h=g.contacts;
  const zeros=k=>new Float64Array(k), range=k=>Array.from({length:k},(_,i)=>i);
  const front=range(n), back=front.map(i=>i+n*(depth-1));
  const edges=[];
  const axes=g.interleaved ? [nc,nx,ny,depth] : g.shape;
  for(let i=0;i<n*depth;i++) {
    let stride=1;
    axes.forEach((width,d)=>{
      if(!(spatial && (d===1 || d===2)) && Math.floor(i/stride)%width<width-1 && (mode!=="axial" || d===3))
        edges.push([i,i+stride,+(d===3),+(d===3 && i<n)]);
      stride*=width;
    });
  }
  if(spatial && mode!=="axial"){
    for(const [a,b] of spatial)for(let z=0;z<depth;z++)for(let c=0;c<nc;c++)
      edges.push([z*n+a*nc+c,z*n+b*nc+c,0,0]);
  }
  const graph=tissue({...m,shape:[nx,ny,nc*depth],edges,ports:[],substeps:g.ticks});
  // Normalize against a uniform wave. Geometry and gain have no label input.
  const gain=graph.pulse(front,front.map(()=>1),[back[0]])[0];
  function travel(v,reverse=false,split=false){
    if(mode==="direct")return v;
    return graph.pulse(reverse?back:front,v,reverse?front:back,{split}).map(x=>x/gain);
  }

  // A complete cue has one shared mean and sum(count-1) contrasts.
  // Helmert contrasts preserve inner products between complete cues.
  const folded=g.format==="folded-picture-v1";
  function pairedSymbols(){
    const mean=Math.sqrt(g.slots.reduce((a,k)=>a+1/k,0));
    let offset=1;
    return g.slots.flatMap(count=>{
      const rows=range(count).map(i=>{
        const half=Array(h/2).fill(0);
        half[0]=1/(count*mean);
        for(let k=1;k<count;k++)
          half[offset+k-1]=(i<k?1:i===k?-k:0)/Math.sqrt(k*(k+1));
        return [...half,...half].map(v=>v/Math.SQRT2);
      });
      offset+=count-1;
      return rows;
    });
  }
  const symbols=folded?pairedSymbols():range(g.slots.reduce((a,b)=>a+b)).map(k=>range(h).map(j=>{
    let sign=1;
    for(let b=k&j;b;b&=b-1)sign=-sign;
    return sign/Math.sqrt(h);
  }));
  function encode(ids){
    if(ids.length!==g.slots.length)throw Error("bad port count");
    const x=zeros(h);
    let offset=0;
    ids.forEach((id,s)=>{
      if(!Number.isInteger(id)||id<0||id>=g.slots[s])throw Error("bad token");
      symbols[offset+id].forEach((a,j)=>x[j]+=a);
      offset+=g.slots[s];
    });
    return x;
  }
  function ink(rgb){
    if(rgb.length!==n || !rgb.every(v=>Number.isInteger(v)&&v>=0&&v<=255))
      throw Error("expected a full RGB exposure");
    return rgb.map(v=>1-v/255);
  }
  // Each receptor owns h plastic contacts. There is only one trainable array.
  const W=new Float32Array(n*h);
  // The second half of a receptor's contacts lives forty rows away.
  const apart=folded && g.layout==="apart";
  const address=(i,j)=>((apart && j>=h/2)?(i+n/2)%n:i)*h+j;
  let gap=null;
  function read(i,j){
    if(!folded)return W[i*h+j];
    const a=address(i,j), b=address(i,j^8);
    if(!gap)return W[a]||W[b];
    const available=k=>!gap||!gap.has(Math.floor(k/(nx*nc*h)));
    // Two equal banks. A disconnected route contributes through its mate.
    if(!available(a))return available(b)?W[b]:0;
    return W[a] || (available(b)?W[b]:0);
  }
  function interrupt(rows){
    if(!folded || !Array.isArray(rows) || !rows.every(y=>Number.isInteger(y)&&y>=0&&y<ny))
      throw Error("invalid contact interruption");
    gap=new Set(rows);
    gram=undefined;
  }
  if(saved!=null){
    const bytes=Uint8Array.from(atob(saved),c=>c.charCodeAt(0));
    if(bytes.length!==W.byteLength)throw Error("bad checkpoint");
    new Uint8Array(W.buffer).set(bytes);
    if(!W.every(v=>Number.isFinite(v)&&Math.abs(v)<8))throw Error("bad contact");
    if(folded)for(let i=0;i<n;i++){
      const a=i*h,b=address(i,8);
      if(W.subarray(a,a+8).every(v=>v===0)||W.subarray(b,b+8).every(v=>v===0))continue;
      for(let j=0;j<8;j++)if(W[a+j]!==W[b+j])throw Error("conflicting picture banks");
    }
  }
  function practice(rows){
    gram=undefined;
    const examples=rows.map(({ports,rgb})=>[encode(ports),travel(ink(rgb),true)]);
    let seed=g.founder.seed;
    for(let pass=0;pass<g.passes;pass++){
      for(let i=examples.length-1;i>0;i--){
        seed=(Math.imul(seed,1664525)+1013904223)>>>0;
        const j=seed%(i+1);
        [examples[i],examples[j]]=[examples[j],examples[i]];
      }
      for(const [x,y] of examples)for(let i=0;i<n;i++){
        let error=y[i];
        for(let j=0;j<h;j++)error-=read(i,j)*x[j];
        const change=(g.development?.rate ?? .24)*error;
        if(folded){
          for(let j=0;j<8;j++){
            const updated=read(i,j)+change*x[j];
            W[address(i,j)]=W[address(i,j+8)]=updated;
          }
        }else for(let j=0;j<h;j++)W[i*h+j]+=change*x[j];
      }
    }
  }
  function draw(ids,split){
    const x=encode(ids), face=zeros(n);
    for(let i=0;i<n;i++)for(let j=0;j<h;j++)face[i]+=read(i,j)*x[j];
    return Array.from(travel(face,false,split),v=>Math.round(255*Math.max(0,Math.min(1,1-v))));
  }

  // Settle the same contacts in reverse by minimizing squared reconstruction
  // error. The small Gram matrix is transient, never fitted or checkpointed.
  let gram;
  const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
  function describe(rgb,split){
    const y=travel(ink(rgb),true,split), b=zeros(h);
    if(!gram){
      gram=range(h).map(()=>zeros(h));
      for(let j=0;j<h;j++)for(let k=0;k<=j;k++){
        let s=0;
        for(let i=0;i<n;i++)s+=read(i,j)*read(i,k);
        gram[j][k]=gram[k][j]=s+(j===k ? .001 : 0);
      }
    }
    for(let i=0;i<n;i++)for(let j=0;j<h;j++)b[j]+=read(i,j)*y[i];
    let x=zeros(h), r=b, p=r, rr=dot(r,r);
    for(let t=0;t<2*h && rr>1e-14;t++){
      const v=gram.map(row=>dot(row,p)), step=rr/dot(p,v);
      x=x.map((a,j)=>a+step*p[j]);
      r=r.map((a,j)=>a-step*v[j]);
      const next=dot(r,r);
      p=r.map((a,j)=>a+next/rr*p[j]);
      rr=next;
    }
    let off=0;
    const scores=g.slots.map(count=>{
      const s=symbols.slice(off,off+count).map(w=>dot(w,x));
      off+=count;return s;
    });
    return {ports:scores.map(s=>Math.max(...s)-Math.min(...s)<.05 ? null :
      s.indexOf(Math.max(...s))),scores};
  }
  function exchange(a,b){
    const d=symbols[a].map((v,j)=>v-symbols[b][j]);
    for(let i=0;i<n;i++){
      const row=range(h).map(j=>read(i,j)), amount=dot(row,d);
      for(let j=0;j<h;j++)W[address(i,j)]=row[j]-amount*d[j];
    }
    gram=undefined;
  }
  function save(){
    const physical=W;
    if(typeof Buffer!=="undefined")return Buffer.from(physical.buffer).toString("base64");
    let bytes="";
    for(const b of new Uint8Array(physical.buffer))bytes+=String.fromCharCode(b);
    return btoa(bytes);
  }
  return {practice,draw,describe,exchange,save,interrupt};
}
