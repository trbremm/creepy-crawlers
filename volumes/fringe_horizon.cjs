/* node volumes/fringe_horizon.cjs. No changes to the playable engine. */
const {N,size,at,start,field,decide,step}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');
const ages=[0,1,2,4,8,16,32,48,64,80,96,128,160,192];
const total=a=>a.reduce((x,y)=>x+y,0);
const diff=(a,b)=>a.reduce((n,x,i)=>n+(x!==b[i]),0);
function update(h,retention,write){
  const out=new Float64Array(size);
  for(let i=0;i<size;i++){
    const x=i%N,y=i/N|0;
    out[i]=retention*(.5*h[i]+.125*(h[at(x-1,y)]+h[at(x+1,y)]+h[at(x,y-1)]+h[at(x,y+1)]))
      +.85*write[i];
  }
  return out;
}
function replay(seed){
  let s=start(seed);
  const writes=[];
  for(let t=0;t<192;t++){
    const next=step(s);
    writes.push(next.cells.map((v,i)=>+(v!==s.cells[i])));
    s=next;
  }
  const f=field(s.phase), ref=step(s).cells;
  function compare(h){
    const g=field(h);
    return [diff(f.near,g.near),diff(f.extra,g.extra),diff(ref,decide(s.cells,g.near,g.extra))];
  }
  console.log('seed',seed,'window / near / extra / fates');
  for(const age of ages){
    let h=new Float64Array(size);
    for(let i=192-age;i<192;i++) h=update(h,.92,writes[i]);
    if(age===192) assert.deepEqual(h,s.phase);
    console.log(age,...compare(h));
    if(age===32){
      const frac=(total(s.phase)-total(h))/total(h);
      const alt=s.phase.map((v,i)=>v-frac*h[i]);
      assert(Math.abs(total(alt)-total(h))<1e-7);
      console.log('equal mass removed from recent',...compare(alt));
    }
  }
}

const blank=()=>new Float64Array(size);
const tips=[[1,0],[-1,0],[0,1],[0,-1]];
const stamp=blank();
for(const [x,y] of tips)stamp[at(x,y)]=1;
const arms=['fading','absent','undamped','matched','stop64'];
const cells=(x,y,t)=>{
  const c=new Uint8Array(size);
  for(let k=-1;k<=1;k++) c[t%2?at(x,y+k):at(x+k,y)]=1;
  return c;
};
// On a perfect blinker path all four tips change each tick. The centre
// keeps two neighbours. Only the two new tips can see all three live cells.
// Translation preserves diffusion. Keep four tip values because floating-point sums can differ under rotation.
// Each intact step writes four tips. Diffusion preserves the sum, so use the exact geometric series independent of traversal order.
const matchScale=t=>(1-.92**t)/(.08*t);
function sweep(){
  let fade=blank(),full=blank(),stop=blank();

  const ties=new Set();
  const variants=['native','short','long'];
  const records=Object.fromEntries(variants.map(v=>[v,Object.fromEntries(arms.map(a=>[a,new Uint16Array(size)]))]));
  for(let t=0;t<256;t++){
    const dx=t%2,dy=1-dx;
    const phase={fading:fade,absent:blank(),undamped:full,matched:full,stop64:stop};
    for(const arm of arms){
      const scale=arm==='matched' && t ? matchScale(t) : 1;
      const read=(x,y)=>field(blank().fill(phase[arm][at(x,y)]*scale));
      const left=read(-dx,-dy),right=read(dx,dy);
      for(let i=0;i<size;i++){
        const x=i%N,y=i/N|0;
        const j=at(x-dx,y-dy),k=at(x+dx,y+dy);
        const m=Math.min(left.strength[j],right.strength[k]);
        if(Math.abs(left.strength[j])<1e-12||Math.abs(right.strength[k])<1e-12) ties.add(i);
        if(!records.native[arm][i] && !(left.near[j]&&right.near[k])) records.native[arm][i]=t+1;
        if(!records.short[arm][i] && m < -1e-12) records.short[arm][i]=t+1;
        if(!records.long[arm][i] && m < 1e-12) records.long[arm][i]=t+1;
      }
    }
    fade=update(fade,.92,stamp);
    full=update(full,1,stamp);
    stop=update(stop,.92,t<64?stamp:blank());
  }
  console.log('any tip tie across all arms and ages:',ties.size);
  for(const v of [...variants,'tie-free']){
    const fail=records[v]||records.native;
    const indices=Array.from({length:size},(_,i)=>i).filter(i=>v!=='tie-free'||!ties.has(i));
    console.log(v,indices.length);
    for(const a of arms) console.log(a,'alive after 2 16 64 128 256',
      ...[2,16,64,128,256].map(t=>indices.filter(i=>!fail[a][i]||fail[a][i]>t).length));

    const special=indices.filter(i=>!fail.fading[i] && fail.absent[i] && fail.undamped[i]);
    for(const a of arms.slice(1)) console.log('fading wins / losses vs',a,
      indices.filter(i=>!fail.fading[i]&&fail[a][i]).length,
      indices.filter(i=>fail.fading[i]&&!fail[a][i]).length);
    console.log('beats absent and undamped',special.length,'also fails matched',
      special.filter(i=>fail.matched[i]).length,'also needs renewal',special.filter(i=>fail.stop64[i]).length);
    if(v==='tie-free'){
      const pick=indices.find(i=>!fail.absent[i] && fail.fading[i]);
      const x=pick%N,y=pick/N|0;
      console.log('example',x,y,'first failure (0 = intact)',...arms.map(a=>a+'='+fail[a][pick]));
      for(const a of arms) assert.equal(direct(x,y,a),fail[a][pick]);
      console.log('full grid example matched all arms');
    }
  }
  if(process.argv.includes('--verify')){
    const alive=Array.from({length:size},(_,i)=>i).filter(i=>!records.native.fading[i]);
    for(const i of alive) assert.equal(direct(i%N,i/N|0,'fading'),0);
    console.log('full board verified fading survivors',alive.length);
    assert.equal(direct(57,28,'matched'),records.native.matched[57+28*N]);
    console.log('matched example first failure',records.native.matched[57+28*N]);
  }
  return records.native;
}
function direct(x,y,arm){
  let s={cells:cells(x,y,0),phase:blank(),tick:0},raw=blank();
  for(let t=0;t<256;t++){
    const n=step(s,0,arm!=='absent'&&(arm!=='stop64'||t<64));
    if(diff(n.cells,cells(x,y,t+1)))return t+1;
    if(arm==='undamped'||arm==='matched'){
      raw=update(raw,1,n.cells.map((v,i)=>+(v!==s.cells[i])));
      const scale=arm==='matched' ? matchScale(t+1) : 1;
      n.phase=raw.map(v=>v*scale);
    }
    s=n;
  }
  return 0;
}
if(require.main===module){
  if(process.argv.length===4 && !process.argv.includes("--verify")){
    for(const a of arms)console.log(a,direct(+process.argv[2],+process.argv[3],a)||'intact through 256');
  }else{
    [11,29,47].forEach(replay);
    sweep();
  }
}
module.exports={sweep,direct,cells,update};

