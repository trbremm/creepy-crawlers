'use strict';
// Grow an explicit digital genome. No design scores enter the simulator.
const {founder,moves,scenes,run}=require('../../volumes/sex_predator.cjs');
const {develop}=require('../../volumes/genome_colonies.cjs');
const fs=require('node:fs');
const basis=[11,29].map(id=>founder(id)[0]);
function compile(ports,x){
  return ports.map(([sensor,q],i)=>{
    const b=basis[sensor],net=structuredClone(b.net);
    if(i===0 && x!==null){
      net.bud.stride=1.28+.26*x[0];
      net.copy.distance=1.7+.6*x[1];
      net.dock.reach=2+.6*x[2];
      net.fire.gain=3.4+2.4*x[3];
    }
    return {...b,net,hunt:Boolean(sensor),heads:b.heads.map(h=>({...h,angle:h.angle+q*Math.PI/2}))};
  });
}
function measure(g,ws,fresh,cut=false){
  const n=develop(g[0].net),m=moves(g,cut?'mute0':'live');
  let meals=0,alive=0,fed=0;
  for(const s of ws){
    meals+=run(m,s,true).n;
    if(fresh){
      const r=run(m,s);
      alive+=r.alive;fed+=Number(r.alive&&r.n>0);
    }
  }
  return {links:n.links,food:meals/ws.length,...(fresh?{meals,alive,fed}:{} )};
}
if(process.argv[2]==='hatch'){
  const children=JSON.parse(fs.readFileSync(process.argv[3]));
  const ws=scenes(980099,64,true);
  for(const {id,g} of children)console.log(id,measure(g,ws,true), 'cut',measure(g,ws,true,true));
}else{
  const {ports,xs,phase}=JSON.parse(fs.readFileSync(0,'utf8'));
  const fresh=phase==='test',ws=fresh?scenes(980099,64,true):scenes(980011,16,true);
  const out=xs.map(x=>{
    const g=compile(ports,x);
    if(phase==='freeze')return g;
    return measure(g,ws,fresh);
  });
  process.stdout.write(JSON.stringify(out));
}

