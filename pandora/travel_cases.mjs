// The evaluator owns conditions and future outcomes. Only packets reach the board.
import {createTwin} from '../docs/sphero/twin.mjs';
import {random} from './light_world.mjs';
const zero=[0,0];
function trial(angle,units,drag,kind){
  const world=createTwin({start:[5,5],parameters:{width:10,height:10,rollingDrag:drag,observeEvery:1}});
  let prev=[5,5];
  const packets=[];
  const request=[Math.cos(angle),Math.sin(angle)];
  for(let t=0;t<20;t++){
    const on=t<10, driving=on&&['free','blocked'].includes(kind);
    // A clamped shell has a delivered command and zero travel.
    const speed=driving&&kind==='free'?units/200:0;
    const push=on&&kind==='shove'?request.map(v=>.45*v):zero;
    for(let i=0;i<20;i++)world.step({speed,heading:angle},{surfaceAcceleration:push});
    const {position}=world.observe();
    packets.push({increment:position.map((x,i)=>x-prev[i]),
      delivered:driving?request:zero,query:zero});
    prev=position;
  }
  // Sample the next question at rest, after a pause of unobserved duration.
  for(let t=0;t<4;t++)packets.push({increment:zero,delivered:zero,query:t>=2?request:zero});
  return {packets,mm:1000*Math.hypot(prev[0]-5,prev[1]-5)};
}
function batch(seed,count){
  const rng=random(seed),rows=[];
  for(let i=0;i<count;i++){
    const angle=(i%2)*Math.PI/2,units=16+rng()*8,drag=.2+2*rng();
    const repeat=trial(angle,units,drag*(.85+.30*rng()),'free');
    for(const kind of ['free','blocked','shove','veto','wait']){
      const {packets,mm}=trial(angle,units,drag,kind);
      rows.push({i,kind,packets,mm,requested:['free','blocked','veto'].includes(kind),
        target:kind==='free'?repeat.mm:0});
    }
  }
  return rows;
}
console.log(JSON.stringify({school:batch(29,24),development:batch(47,8),exam:batch(1907,24)}));
