// A scalar organ. No access to actuator indices, heading or desired locations.
export function organ(){
  return {points:[],level:0,release:0};
}
export function sample(o,g,point,active){
  if(!active){
    o.points.length=0;
    o.level=o.release=0;
    return;
  }
  const p=o.points,h=g.half;
  p.push(point);
  if(p.length>(g.memory??2*h)+1)p.shift();
  if(p.length>=2*h+1){
    const start=p.at(-2*h-1),mid=p.at(-h-1);
    const dot=(mid[0]-start[0])*(point[0]-mid[0])+
              (mid[1]-start[1])*(point[1]-mid[1]);
    let aligned=Math.max(0,dot);
    if(g.memory){
      // A repeated orbit can have aligned short moves. Limit release by
      // separation from the nearest older sample in the recent trajectory.
      for(let j=0;j<p.length-h;j++){
        const dx=point[0]-p[j][0],dz=point[1]-p[j][1];
        aligned=Math.min(aligned,dx*dx+dz*dz);
      }
    }
    o.release=aligned/(g.scale*g.scale+aligned);
  }
  o.level+=g.release*(o.release-o.level);
}
// Slow exposure discounts repeated success. It recovers when reward fades.
export function effective(o,g,blocked=false){
  return !g||blocked?o.level:o.level/(1+g.gain*o.satisfaction);
}
export function acclimate(o,g){
  o.satisfaction+=g.rate*(o.level-o.satisfaction);
}
export function contacts(nodes){
  return nodes.map(n=>n.inputs.map(()=>({trace:0,change:0})));
}
// Each local trace sees only the arriving signal and the receiving cell's
// change in activity. The same circulating concentration reaches every site.
export function reinforce(lobe,nodes,next,g,level,freeze){
  nodes.forEach(({id,inputs})=>{
    const delta=next[id]-lobe.history[0][id];
    inputs.forEach(({from,delay},k)=>{
      const c=lobe.contacts[id][k];
      if(!freeze)c.change=Math.max(-g.limit,Math.min(g.limit,c.change+g.rate*level*c.trace));
      c.trace+=g.trace*(lobe.history[delay-1][from]*delta-c.trace);
    });
  });
}
