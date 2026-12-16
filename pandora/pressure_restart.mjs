// Resume on the exact sequence of sensed observations, independent of the simulator.
import {readFileSync} from 'node:fs';
import {pressure} from '../docs/frankenbolt/pressure.mjs';
import {birth,sense} from '../docs/frankenbolt/tissue.mjs';
import {random} from '../docs/frankenbolt/habitat.mjs';
import {sprout} from '../docs/frankenbolt/molt.mjs';
import {createHash} from 'node:crypto';

const {board,save}=JSON.parse(readFileSync(0,'utf8'));
const state=save?.brain??birth(board,901);
const law=pressure(board,'seam',save?.law);
const rng=random(901*117);
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
let event=null,checkpoint=null;
for(let block=0;block<32&&!event;block++){
  const short=rng()<.5,duration=short?3:12;
  rng();
  const gap=12+Math.floor(10*rng());
  for(let t=-gap-duration;t<22;t++){
    const light=(t<0&&t>=-duration?60:20)+rng()-.5;
    if(save&&(block<7||(block===7&&t<3)))continue;
    if(!save&&block===7&&t===3)checkpoint={brain:structuredClone(state),law:law.save()};
    const speed=short&&t>=6&&t<11?0:.35;
    sense(board,state,{light,velocity:[speed,0],acceleration:[0,0]});
    const k=law.listen(state);
    if(k>=0){
      event={block,t,...sprout(board,state,k)};
      break;
    }
  }
}
console.log(JSON.stringify({checkpoint,event,digest:hash([state,law.save()])}));
