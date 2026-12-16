import {createInterface} from 'node:readline';
import net from 'node:net';
import {develop} from '../volumes/curious.mjs';
import {createTwin} from '../docs/sphero/twin.mjs';
let attempts=0,brain;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  if(q.board)brain=develop(q.board,q.saved);
  let result={attempts};
  if(q.samples) result={rows:q.samples.map(x=>brain.sense(x,q.cut)),state:brain.save(),attempts};
  if(q.sample) result=brain.sense(q.sample);
  if(q.twin){
    const world=createTwin({start:[2,2],parameters:{width:4,height:4,observeEvery:20}});
    const rows=[];
    for(let i=0;i<60;i++){
      const obs=world.observe(),light=50+10*Math.sin(20*obs.position[0]);
      const intent=brain.sense({...obs,t:i/10,light},q.cut);
      rows.push({position:obs.position,light,intent});
      world.interval({speed:Math.min(20/936,intent.speed),heading:intent.heading},{},20);
    }
    result={rows,attempts};
  }
  console.log(JSON.stringify(result));
}

