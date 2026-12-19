import {createInterface} from 'node:readline';
import {develop} from '../volumes/embryogenesis.mjs';

let boards;
const brains=[];
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line),i=q.id??0;
  if(q.config)boards=q.config;
  let result=true;
  if(q.reset)brains[i]=develop(boards[i],q.state,q.cut);
  else if(q.save)result=brains[i].save();
  else if(q.tape)result=q.tape.map(brains[i].advance);
  else result=brains[i].advance(q.sample);
  if(q.probe)result.pressure=brains[i].inspect();
  process.stdout.write(JSON.stringify(result)+'\n');
}
