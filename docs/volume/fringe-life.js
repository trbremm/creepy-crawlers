/* Two square gratings. Integer carrier phases keep common translations exact. */
const FringeLife = (() => {
  const N=96, size=N*N, tau=2*Math.PI/N;
  const at=(x,y)=>((y%N+N)%N)*N+(x%N+N)%N;
  function start(seed=11){
    let r=seed;
    const cells=Uint8Array.from({length:size},()=>{
      r=(Math.imul(1664525,r)+1013904223)>>>0;
      return r<0.31*2**32;
    });
    return {cells,phase:new Float64Array(size),tick:0};
  }
  function field(phase,shift=0,common=0){
    shift%=N;
    const near=new Uint8Array(size), extra=new Uint8Array(size);
    const strength=new Float64Array(size);
    for(let i=0;i<size;i++){
      const x=i%N,y=i/N|0;
      const a=16*x+common,b=16*y+common;
      const u=15*x+2*y+shift+common,v=15*y-2*x+shift+common;
      const p=Math.cos((u-a)*tau+phase[i]), q=Math.cos((v-b)*tau+phase[i]);
      strength[i]=(p+q)/2;
      near[i]=strength[i]>=0;
      extra[i]=p>q;
    }
    return {near,extra,strength};
  }
  function decide(cells,near,extra){
    const out=new Uint8Array(size);
    for(let i=0;i<size;i++){
      const x=i%N,y=i/N|0,d=near[i]?1:2;
      const n=cells[at(x-1,y)]+cells[at(x+1,y)]+cells[at(x,y-1)]+cells[at(x,y+1)]
        +cells[at(x-d,y-d)]+cells[at(x-d,y+d)]+cells[at(x+d,y-d)]+cells[at(x+d,y+d)];
      out[i]=n===3 || (cells[i]?n===2:extra[i] && n===6);
    }
    return out;
  }
  function step(s,shift=0,write=true,material=null){
    const f=field(s.phase,shift), cells=decide(s.cells,f.near,f.extra);
    const phase=new Float64Array(size);
    const cloth=s.cloth??{};
    let bend;
    if(write && material){
      const load=new Float64Array(144);
      for(let i=0;i<size;i++) if(cells[i]!==s.cells[i])
        load[(i%N>>3)+12*Math.floor(i/(8*N))]+=1/64;
      bend=material.sites(cloth,load,()=>Array.from(load,(_,i)=>({x:i%12*.3,y:(i/12|0)*.3,z:0})));
    }
    for(let i=0;i<size;i++){
      const x=i%N,y=i/N|0,h=s.phase;
      const diffused=0.5*h[i]+0.125*(h[at(x-1,y)]+h[at(x+1,y)]+h[at(x,y-1)]+h[at(x,y+1)]);
      phase[i]=(bend?.[(x>>3)+12*(y>>3)]??0)+0.92*diffused+(write && cells[i]!==s.cells[i]?0.85:0);
    }
    return {cells,phase,tick:s.tick+1,...(bend?{cloth}:{})};
  }
  return {N,size,at,start,field,decide,step};
})();
if(typeof module!=='undefined') module.exports=FringeLife;
