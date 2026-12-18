// Collect the same eight raw distal displacements every tick, including silence.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
const {mesh,state}=JSON.parse(readFileSync(0,'utf8'));
const face=mesh.inputs.map(i=>675+i),graph={...mesh,ports:[]};
const b=tissue(graph,state?.sensor);
for(let i=0;i<72;i++)b.step({});
const base=b.save();
function clip(a,d,gap){
  const lattice=tissue(graph,base);
  const frames=[];
  for(let t=0;t<120;t++){
    if(!t)lattice.excite(mesh.inputs[a]);
    if(t===gap&&d!==null)lattice.excite(mesh.inputs[d]);
    lattice.step({});
    frames.push(lattice.displacement(face));
  }
  return {a,d,gap,frames};
}
const clips=[];
if(!state){
  for(let k=0;k<8;k++)clips.push(clip(k,null,0));
}else{
  for(const gap of [0,1,6,12,24])for(let a=0;a<8;a++)for(let d=0;d<8;d++)
    if(gap||a<d)clips.push(clip(a,d,gap));
}
console.log(JSON.stringify(clips));
