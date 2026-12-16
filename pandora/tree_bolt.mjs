import {createInterface} from 'node:readline';
import net from 'node:net';
import {create} from '../volumes/extrapolator.mjs';
let h, attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
for await(const line of createInterface({input:process.stdin})){
  const m=JSON.parse(line);
  let result={};
  if(m.board) h=create(m.board);
  else if(m.acceleration) result=h.sense(m.acceleration,false,m.signal,m.dt);
  else {
    if(m.project) result.future=h.rollout(m.delivered,false,.1).at(-1).forecast;
    result.forecast=h.commit(m.delivered);
  }
  console.log(JSON.stringify({...result,attempts}));
}
