import {reader} from './reafference.mjs';

// Each predictor learns only its own view of the same displacements.
// A supplied coincidence contact tests for movement consistent with
// intention but greater than predicted by measured actuation.
export function develop(g,saved){
  const intent=reader(g,'short',saved?.intent);
  const effort=reader(g,'short',saved?.effort);
  let previous=saved?.previous??Array(8).fill(0);
  function step(x,command,pickup,plastic){
    const a=intent.step(x,command,plastic);
    const b=effort.step(x,pickup,plastic);
    const replacement=b.events.filter(k=>previous[k]>0&&
      Math.abs(a.residual[k])<=g.threshold&&
      b.residual[k]-a.residual[k]>g.threshold);
    previous=command.slice();
    return {intent:a.events,external:b.events,replacement};
  }
  return {step,save:()=>({intent:intent.save(),effort:effort.save(),previous})};
}
