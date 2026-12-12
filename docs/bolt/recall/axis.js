import {forwardProjection} from './target.js';

// Local averages of paired experience. Positive advantage favours
// reinterpreting the approach from the other end of the body.
export function preference(records,pose,goal) {
  const x=forwardProjection(pose,goal);
  const speed=pose.velocity[0]*Math.cos(pose.th)+pose.velocity[1]*Math.sin(pose.th);
  let sum=0, mass=0;
  for(const [bearing,motion,original,reversed] of records){
    const w=Math.exp(-(((bearing-x)/.09)**2+((motion-speed)/.13)**2));
    sum+=w*(original-reversed);
    mass+=w;
  }
  return mass ? sum/mass : 0;
}
export const makeAxis=records=>(pose,goal)=>preference(records,pose,goal)>0;
