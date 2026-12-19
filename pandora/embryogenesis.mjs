import {createInterface} from 'node:readline';
import {develop} from '../volumes/embryogenesis.mjs';
import {embryo} from '../volumes/embryogenesis_ii.mjs';

let boards;
const brains=[];
const saved=[];
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line),i=q.id??0;
  if(q.config)boards=q.config;
  let result=true;
  if(q.cache)saved[i]=q.cache;
  else if(q.reset){
    const make=boards[i].material?embryo:develop;
    brains[i]=make(boards[i],q.cached?saved[i]:q.state,q.cut);
  }
  else if(q.save)result=brains[i].save();
  else if(q.tape)result=q.tape.map(brains[i].advance);
  else result=brains[i].advance(q.sample);
  if(q.probe)result.pressure=brains[i].inspect();
  process.stdout.write(JSON.stringify(result)+'\n');
}
