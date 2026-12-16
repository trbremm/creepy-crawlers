// Isolated rolling bodies. Only encoded brain commands enter the twin.
import {createTwin} from '../docs/sphero/twin.mjs';
import {createInterface} from 'node:readline';
let worlds;
for await(const line of createInterface({input:process.stdin})){
  const request=JSON.parse(line);
  if(request.reset) worlds=Array.from({length:request.reset},()=>createTwin({start:[2,2],parameters:{width:4,height:4,observeEvery:20}}));
  else request.commands.forEach((cmd,i)=>worlds[i].interval(cmd,{},20));
  console.log(JSON.stringify(worlds.map(w=>w.observe())));
}
