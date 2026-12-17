// Compare yesterday's forecast with simply repeating the previous sample.
// Score each receptor in its own units and ignore stationary exact matches.
export function progress(lobe,raw,g){
  const o=lobe.interest;
  let advantage=0;
  lobe.learn.forEach((p,j)=>{
    if(p.last===null)return;
    const hold=Math.abs(raw[j]-p.last),miss=Math.abs(raw[j]-p.forecast);
    advantage+=(hold-miss)/(.01+hold+miss);
  });
  advantage/=lobe.learn.length;
  o.fast+=g.fast*(advantage-o.fast);
  o.slow+=g.slow*(advantage-o.slow);
  o.level=Math.tanh(g.sensitivity*Math.max(0,o.fast-o.slow));
}
export function sensitivity(base,level,g){
  return base+(1-base)*level*g.gain;
}
