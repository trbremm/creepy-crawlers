import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {prepare} from '../engine.mjs';
const [compiled, generated] = process.argv.slice(2);
if (!compiled || !generated) throw new Error('Usage: node volumes/bench/native_smoke.mjs reflex.json reflex.mjs');
const {run0} = await import(pathToFileURL(generated));
const {program,timeline}=JSON.parse(readFileSync(compiled,'utf8')).runs[0];
const inputs=prepare(program,timeline).timeline;
let checksum=0;
function workload(count){
  for(let n=0;n<count;n++){
    inputs[0][0][1]=4+(n%7)*0.125;
    const out=run0(inputs);
    checksum+=out[(n+6)%120][0];
  }
}
workload(2000);
const samples=[];
for(let i=0;i<5;i++){
  const start=performance.now();
  workload(20000);
  samples.push((performance.now()-start)*1000/20000);
}
samples.sort((a,b)=>a-b);
console.log("JS microseconds per 120 ticks",samples[2],"checksum",checksum);
