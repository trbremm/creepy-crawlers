import {trial,ring} from './axis-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
const axis=makeAxis(records);
for(const body of [[1,1],[.65,1],[1,.65]])for(let visit=1;visit<=24;visit++){
  for(const [heading,f] of ring(.23,310+visit).entries()){
    const arms=[false,true].map(reverse=>{
      let pilot,prior;
      const watts=[];
      const r=trial({...f,body,observe(p,t){
        pilot=p;
        if(t)watts.push(p.energy.sample.driveWatts);
      }},(pose,goal)=>{prior=axis(pose,goal);return reverse;});
      watts.push(pilot.energy.sample.driveWatts);
      return {prior,supply:r.supply,drive:r.drive,hits:r.hits,arrived:r.targets,watts};
    });
    console.log(JSON.stringify({body,visit,heading,arms}));
  }
}
