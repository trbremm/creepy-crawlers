import {readFileSync} from 'node:fs';

import {tissue} from '../volumes/voice.mjs';
const {seed,stages,tests,pulses,sites:inside}=JSON.parse(readFileSync(0,'utf8'));
const join=(a,b)=>({x:a.x.concat(b.x),v:a.v.concat(b.v),
  load:a.load.concat(b.load,Array(25).fill(0))});
const frames=[],front=[],mature=[];
const full=tissue({...stages[2],ports:[]});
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
        const primary=name.startsWith('A');
        const pulse=primary&&j===15+(x%31);
        const site=50+mesh.inputs[keys[(x>>>12)%keys.length]];
        if(pulse&&pulses)b.excite(site);
        if(j===72)b.excite(mesh.inputs[k]);
        // Equal experience on an already assembled body starting at rest.
        if(primary){
          if(pulse)full.excite(site);
          if(j===72)full.excite(mesh.inputs[k]);
          full.step({});
          mature.push(full.displacement(inside));
        }
        b.step({});
        if(name.startsWith('A'))front.push(b.displacement(inside));
        if(name.endsWith('D'))frames.push(b.displacement(face));
      }
    }
  }
  return b.save();
}
const [a,b,c,d]=Array.from('ABCD',k=>run(0,k));
const ab=run(1,'AB',join(a,b)),cd=run(1,'CD',join(c,d));
const mesh=stages[2],saved=join(ab,cd),sites=mesh.inputs.map(i=>675+i);
const near=[];
const trials=tests.map(({hits,internal})=>{
  const trace=[];near.push(trace);
  const body=tissue({...mesh,ports:[]},saved);
  return Array.from({length:240},(_,tick)=>{
    for(const [t,k,p] of hits)if(t===tick)body.excite(mesh.inputs[k],p);
    for(const [t,k,p,z] of internal)if(t===tick)body.excite(mesh.inputs[k]+25*z,p);
    body.step({});
    trace.push(body.displacement(inside));
    return body.displacement(sites);
  });
});
console.log(JSON.stringify({frames,trials,front,near,mature:tests.length?mature:undefined}));
