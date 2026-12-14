'use strict';
// A single accepted angular radius must cover its return and exclude a switch.
const {flight,read,weights,rad,wrap}=require('./viewpoint.cjs');
const {heading}=window.RhythmFlight;
const results=[];
for(const side of [-1,1]){
  const poses=flight(side,25);
  for(const gap of [65,135]){
    const before=poses[25], after=poses[25+gap];
    const turn=heading(after.R)[1]-heading(before.R)[1];
    let worstReturn=0, closestSwitch=Infinity, impossible=0, oracle=0, count=0, first=null;
    for(let k=-6;k<6;k++) for(const [seed,w] of weights.entries()){
      const scans=f=>[.10,.22].map(d=>read(f,k*2.5*rad,d,w,null,before.p));
      const old=scans(before), now=scans(after);
      for(const i of [0,1]){
        const errors=pred=>now.map(x=>Math.abs(wrap(x.value-pred))/rad);
        const yaw=errors(old[i].value-turn);
        // Oracle knows initial world ray, source depth and both camera poses.
        const exact=errors(now[i].truth);
        if(exact[i]<exact[1-i]) oracle++;
        worstReturn=Math.max(worstReturn,yaw[i]);
        closestSwitch=Math.min(closestSwitch,yaw[1-i]);
        if(yaw[i]>=yaw[1-i]){
          impossible++;
          if(!first) first={phase:k*2.5,seed:seed+1,source:i,keep:yaw[i],reject:yaw[1-i]};
        }
        count++;
      }
    }
    results.push({side,gap,count,impossible,oracle,worstReturn,closestSwitch,first});
  }
}
console.log(JSON.stringify(results,null,2));
