import {createInterface} from 'node:readline';
import {pair} from '../volumes/hemispheres.mjs';
let creature;
for await(const line of createInterface({input:process.stdin})){
  const p=JSON.parse(line);
  if(p.board)creature=pair(p.board,p.practice,p.cut,p.saved);
  console.log(JSON.stringify(p.sample?creature.step(p.sample):p.save?creature.save():true));
}
