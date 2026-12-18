// Physical specimen and transport. Only the tissue selects a port.
import {investigator} from '../volumes/causal_dream.mjs';

export function tick(world,history,base,holds){
  return world.parents.map((p,i)=>{
    if(world.gate && i===(world.receiver??3)){
      const count=history.at(-1).reduce((a,b,j)=>a+(i===j?0:b),0);
      return holds[i]??(world.gate==="any"?Number(count>0):count%2);
    }
    const earlier=history[history.length-world.lags[i]];
    return holds[i]??(p<0||!earlier?base:earlier[p]);
  });
}

export function run({board,world,mode,backgrounds,cut={},saved,replay}) {
  const pupil=investigator(board,saved,cut);
  const rest=b=>Array(4).fill(b);
  const log=[];
  if(mode==="pair"){
    const {ports,drive}=pupil.pair();
    const flash=rest(0);
    for(const i of ports)flash[i]=1;
    const arrival=tick(world,[flash],0,rest(null));
    pupil.observePair(flash,arrival);
    return {saved:pupil.save(),ports,drive,flash,arrival};
  }
  if(replay){
    for(const {base,flash,arrivals} of replay)
      pupil.observe(rest(base),flash.slice(1).concat(flash[0]),arrivals);
    return {saved:pupil.save(),log};
  }
  for(const base of backgrounds){
    const {port,drive}=pupil.choose();
    const flash=rest(base);
    flash[mode==="stuck"?0:mode==="cycle"?log.length%4:port]=1-base;
    if(mode==="passive")flash.fill(1-base);
    const history=[flash];
    if(mode==="settled"){
      const hold=rest(null); hold[port]=1-base;
      for(let i=0;i<3;i++)history.push(tick(world,history,base,hold));
    }
    const arrivals=[];
    for(let i=0;i<board.gene.delays;i++){
      const next=mode==="passive"?flash:tick(world,history,base,rest(null));
      history.push(next);
      arrivals.push(next);
    }
    const read=flash;
    pupil.observe(rest(base),read,arrivals);
    log.push({port,drive,base,flash,read,arrivals});
  }
  return {saved:pupil.save(),log};
}
