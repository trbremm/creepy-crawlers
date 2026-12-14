/** Compare the compiled clock to the external beacon after two equal intervals.
 * Run from an extracted v1 or updated kit with its own code and board. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const {loadLive} = await import(pathToFileURL(resolve('volumes/robot_live.mjs')));
const step = loadLive(JSON.parse(readFileSync(process.argv[2] || 'volumes/robots/listening.compiled.json')));
const failures = [], examples = [];
let passed=0;
for(const period of [8,12,16]) for(let offset=0;offset<8;offset++) {
  let control;
  for(const parked of [false,true]) {
    step.reset();
    const twin=FrankenParts.createTwin({start:[.32,.825]});
    const clocks=[], misses=[], pushes=[], edits=[];
    const confirmed=24+2*period;
    for(let t=0;t<=confirmed+4*period;t++) {
      const beat=t<24?t%8===offset:(t-24)%period===0;
      const knocks=!parked?[]:t===39?[0,250,500,1700]:t===57?[0,250,500,750]:[];
      const {drive_mps:v,trace:{pulse:p}}=step({beat,knocks,x_m:twin.observe().position[0]});
      clocks.push(p);
      if(p.edit) edits.push([t,p.packet.id,p.packet.v,p.packet.phase,p.edit.join.path]);
      if(t>confirmed+1 && (p.tick!==beat || !!v!==(beat && !(parked && t<57)))) misses.push(t);
      if(t>=57 && v) pushes.push(t);
      const cmd={speed:Math.abs(v),heading:v<0?Math.PI:0};
      for(let j=0;j<40;j++)twin.step(cmd);
    }
    if(control) assert.deepEqual(clocks,control);
    else control=clocks;
    if(misses.length) failures.push({period,offset,parked,misses});
    else passed++;
    if(offset===1 && period===12) examples.push({parked,pushes,edits});
  }
}
console.log(JSON.stringify({passed,failures,examples}));
if(!process.argv.includes('--baseline')) assert.equal(passed,48);
