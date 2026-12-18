// Reproduce #324's physical pressure alone. Neither predictive sheet
// projects back to Voice. Verify the complete physical checkpoint.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {tissue} from '../volumes/voice.mjs';
const {seed,stages,state}=JSON.parse(readFileSync(0,'utf8'));
const join=(a,b)=>({x:a.x.concat(b.x),v:a.v.concat(b.v),
  load:a.load.concat(b.load,Array(25).fill(0))});
const frames=[],truth=[];
function run(index,name,saved){
  const mesh=stages[index],keys=mesh.boundary,b=tissue({...mesh,ports:[]},saved);
  const face=mesh.inputs.map(i=>175*name.length-25+i);
  let x=seed*79+name.charCodeAt(0)*31+name.length;
  for(let block=0;block<3;block++){
    const remaining=keys.concat(keys.slice(0,-1),keys.slice(0,-1));
    while(remaining.length){
      x=(Math.imul(x,1664525)+1013904223)>>>0;
      const k=remaining.splice(x%remaining.length,1)[0];
      for(let j=0;j<73+[32,38,59][index];j++){
        if(j===72){
          b.excite(mesh.inputs[k]);
          if(index===2)truth.push([frames.length,k]);
        }
        b.step({});
        if(index===2)frames.push(b.displacement(face));
      }
    }
  }
  return b.save();
}
const [a,b,c,d]=Array.from('ABCD',k=>run(0,k));
const ab=run(1,'AB',join(a,b)),cd=run(1,'CD',join(c,d));
const final=run(2,'ABCD',join(ab,cd));
assert.deepEqual(final,state.sensor);
const end=frames.length;
const body=tissue(stages[2],final);
for(let i=0;i<72;i++){
  body.step({});
  frames.push(body.displacement(stages[2].inputs.map(k=>675+k)));
}
console.log(JSON.stringify({frames,end,truth}));
