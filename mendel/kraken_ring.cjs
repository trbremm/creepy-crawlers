const parent=require('./kraken_rhythm.cjs');
const routes=require('./kraken_routes.cjs');
// One sector per peripheral root. Growth uses the same law at every address.
function read(g){
  if(g?.version!==1||Object.keys(g).sort().join()!=='parent,rate,returnGain,ringGain,version'||
     ![g.rate,g.returnGain,g.ringGain].every(v=>Number.isFinite(v)&&v>=0&&v<=1))
    throw Error('Invalid ring genome');
  const {nodes,plasticity:p}=parent.read(g.parent);
  const skin=routes.read({version:16,parent:g.parent,periods:[5,7],orders:[2,3],persist:.997,rate:.25,gain:40});
  const sites=[];
  function site(leak=0){return sites.push({leak,edges:[]})-1}
  function link(to,from,gain,gate=-1){sites[to].edges.push({from,gain,gate,sensitivity:1})}
  const sectors=Array.from({length:8},()=>({
    up:site(),ring:site(.42),eye:site(.6),delay:site(),memory:site(1),
    prediction:site(),error:site(),focus:site(.68),down:site()
  }));
  sectors.forEach((s,i)=>{
    const a=sectors[(i+7)%8],b=sectors[(i+1)%8];
    link(s.ring,s.up,.45);
    for(const n of [a,b])link(s.ring,n.ring,.24);
    link(s.delay,s.eye,1);
    link(s.prediction,s.memory,1,s.eye);
    // Predict the next ascending signal from local visual pressure.
    link(s.memory,s.up,g.rate,s.delay);
    link(s.memory,s.prediction,-g.rate,s.delay);
    link(s.error,s.up,1); link(s.error,s.prediction,-1);
    link(s.focus,s.error,g.returnGain);
    for(const n of [a,b])link(s.focus,n.focus,-.12);
    link(s.down,s.eye,1);
    link(s.down,s.eye,1,s.focus);
  });
  const ring={sites,sectors,gain:g.ringGain};
  return {nodes,plasticity:{...p,glands:{...p.glands,spread:0},touchTrace:skin.plasticity.touchTrace,ring}};
}
module.exports={read};
