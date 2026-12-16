// Shared frozen router for the listening tree and the meadow food eye.
globalThis.TreeCore = (() => {
const tau=2*Math.PI, {edges,weights}=clockData;
const sig=x=>1/(1+Math.exp(-x));
function blank(){
  const h=new Float64Array(255); h[0]=1;
  return {h,pipeline:[],t:0,arrivals:[],active:[]};
}
function advance(s,speed,common=0,shift=0,mute=false,skip=false,carrier=s.t){
  const a=tau*16*(carrier+.5)/128+common;
  s.pipeline.unshift([a,a+tau*(speed*s.t+.5+shift)/128,mute]);
  s.pipeline.length=Math.min(7,s.pipeline.length);
  const emission=new Float64Array(254), [bias,gain,match]=weights.gate;
  for(let i=0;i<127;i++){
    const pair=s.pipeline[Math.floor(Math.log2(i+1))];
    for(let side=0;side<2;side++){
      const angle=side?-.7:.7;
      let power=0;
      if(pair){
        const x=pair[0]+32*angle, y=pair[1]+(32-Math.PI/1.4)*angle;
        power=pair[2] ? .25 : ((Math.cos(x)+Math.cos(y))**2+(Math.sin(x)+Math.sin(y))**2)/4;
      }
      emission[2*i+side]=sig(bias+gain*s.h[i]+match*(power>.5));
    }
  }
  s.h.fill(0);s.h[0]=1;
  for(const [i,j,weight] of edges)s.h[j+1]+=emission[i]*weight;
  s.active=[];
  for(let i=1;i<255;i++){
    s.h[i]=sig(weights.read_bias+weights.read_gain*s.h[i]);
    if(i>=127&&s.h[i]>.5)s.active.push(i-127);
  }
  if(!skip)for(const p of s.pipeline){p[0]=(2*p[0])%tau;p[1]=(2*p[1])%tau}
  s.arrivals.unshift(s.active); s.arrivals.length=Math.min(18,s.arrivals.length);s.t++;
}
return {blank,advance};
})();
