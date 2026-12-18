// Independent mechanical replay. Sample the pickup mount on the outer face.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
const {mesh,sites,commands}=JSON.parse(readFileSync(0,'utf8'));
const body=tissue({...mesh,ports:[]});
const trace=commands.map(row=>{
  row.forEach((v,k)=>{if(v)body.excite(mesh.inputs[k],v);});
  body.step({});
  return [body.displacement(sites),body.displacement(mesh.inputs)];
});
console.log(JSON.stringify(trace));
