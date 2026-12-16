// Same endpoint, different lighting. Compare the bends and brightness
// relative to each strip. Neither the absolute pose nor a clock is a cue.
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export function compareStrip(map,end,walk){
  const n=walk.length,base=end-n+1;
  let step=0,bend=0,offset=0,change=0,variation=0,spread=0,previous=0;
  let bias=0;
  for(let i=0;i<n;i++){
    const s=map[base+i],w=walk[i];
    const d=w.lux-s.lux;
    offset+=d/n;
    if(i){
      change+=Math.abs(d-previous)/(n-1);
      variation+=Math.abs(w.lux-walk[i-1].lux)/(n-1);
      step+=Math.abs(s.step-w.step)/(n-1);
      bias+=(s.step-w.step)/(n-1);
    }
    previous=d;
    bend+=Math.abs(wrap(w.yaw-walk[n-1].yaw-s.yaw+map[end].yaw))/n;
  }
  for(let i=0;i<n;i++)spread+=Math.abs(walk[i].lux-map[base+i].lux-offset)/n;
  return {offset,x:[step*100,bend*10,spread/10,change/5,variation/5,
    Math.abs(bias)*100,Math.abs(offset)/100,Math.abs(previous-offset)/10]};
}
