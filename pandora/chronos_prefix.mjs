// Recover the actual 72 ticks immediately preceding the original test.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
const {board,state}=JSON.parse(readFileSync(0,'utf8'));
const body=tissue({...board.mesh,ports:[]},state.sensor);
console.log(JSON.stringify(Array.from({length:72},()=>{
  body.step({});
  return body.displacement(board.sites);
})));
