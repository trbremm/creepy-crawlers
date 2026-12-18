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

  // Orthogonal signed sensory patterns spread each token over every contact.
  const symbols=range(g.slots.reduce((a,b)=>a+b)).map(k=>range(h).map(j=>{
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
  if(saved!=null){
    const bytes=Uint8Array.from(atob(saved),c=>c.charCodeAt(0));
    if(bytes.length!==W.byteLength)throw Error("bad checkpoint");
    new Uint8Array(W.buffer).set(bytes);
    if(!W.every(v=>Number.isFinite(v)&&Math.abs(v)<8))throw Error("bad contact");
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
        const a=i*h;
        let error=y[i];
        for(let j=0;j<h;j++)error-=W[a+j]*x[j];
        const change=(g.development?.rate ?? .24)*error;
        for(let j=0;j<h;j++)W[a+j]+=change*x[j];
      }
    }
  }
  function draw(ids,split){
    const x=encode(ids), face=zeros(n);
    for(let i=0;i<n;i++)for(let j=0;j<h;j++)face[i]+=W[i*h+j]*x[j];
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
        for(let i=0;i<n;i++)s+=W[i*h+j]*W[i*h+k];
        gram[j][k]=gram[k][j]=s+(j===k ? .001 : 0);
      }
    }
    for(let i=0;i<n;i++)for(let j=0;j<h;j++)b[j]+=W[i*h+j]*y[i];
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
      const row=W.subarray(i*h,(i+1)*h), amount=dot(row,d);
      for(let j=0;j<h;j++)row[j]-=amount*d[j];
    }
    gram=undefined;
  }
  function save(){
    if(typeof Buffer!=="undefined")return Buffer.from(W.buffer).toString("base64");
    let bytes="";
    for(const b of new Uint8Array(W.buffer))bytes+=String.fromCharCode(b);
    return btoa(bytes);
  }
  function compete(inputs,price,split){
    const traces=inputs.map(v=>travel(v,true,split));
    const baseline=zeros(n);
    for(const trace of traces)for(let i=0;i<n;i++)baseline[i]+=trace[i]/traces.length;
    const scores=traces.map(trace=>{
      let votes=0;
      for(let i=0;i<n;i++)votes+=Math.max(0,trace[i]-baseline[i]);
      return votes/n;
    });
    return {scores,ids:range(scores.length).filter(i=>scores[i]>price)};
  }
  return {practice,draw,describe,exchange,save,compete};
}
