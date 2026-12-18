// External apparatus only. The reader runs in another process.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
const {board:{mesh,sites},worlds}=JSON.parse(readFileSync(0,'utf8'));
const output=worlds.map(({ticks,hits,cut=false})=>{
  const graph={...mesh,ports:[],edges:mesh.edges.map(([a,b,z,t])=>[a,b,z,t===2])};
  const body=tissue(graph);
  let j=0;
  const frames=[];
  for(let t=0;t<ticks;t++){
    while(j<hits.length&&hits[j][0]===t){
      const [,k,p]=hits[j++];
      body.excite(mesh.inputs[k],p);
    }
    body.step({},{split:cut});
    frames.push(body.displacement(sites));
  }
  if(j!==hits.length)throw Error('untested impacts');
  return frames;
});
console.log(JSON.stringify(output));
