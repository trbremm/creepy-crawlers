 // Exploratory moving shelter. Only the experimenter knows about the jumps.
import {createPillbug, course} from '../docs/pillbug/sim.mjs';
import {implant} from '../docs/pillbug/implant.mjs';

const runs=[];
for(const seed of [1,2,3]) for(const distance of [.15,1.35]) for(const history of [true,false]){
  const mind=implant(seed,history), scent=[], pulses=[];
  const bug=createPillbug({seed,world:course('smooth'),mind:(x,c,e)=>{
    scent.push(x);
    return mind(x,c,e);
  }});
  const row={seed,distance,history,pulses,scent};
  for(let tick=0;tick<600;tick++){
    const [x,y]=bug.snapshot().position;
    if(tick===100 || tick===136) bug.setGoal([x+(tick===100?.65:distance),y]);
    bug.step();
    const s=bug.snapshot();
    if(s.echo.pulse) pulses.push(tick);
    if(tick===141) row.command=s.echo.command;
    if(tick===205) row.gap=s.distance;
    if(tick>=136 && s.senses.cover) row.touch??=tick;
    if(tick>=136 && s.arrivedAt!==null) row.settle??=tick;
  }
  runs.push(row);
}
if(process.argv.includes('--json')) console.log(JSON.stringify(runs));
else console.table(runs.map(({scent,...r})=>({...r,jump:+(scent[136]-scent[135]).toFixed(3),gap:+r.gap.toFixed(3)})));
