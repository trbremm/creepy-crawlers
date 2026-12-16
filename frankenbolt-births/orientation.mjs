// Isolate the shared core with ring readout disconnected and no sensory ports.
import {develop} from '../volumes/curious.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const source=JSON.parse(readFileSync(new URL('../frankenbolt-roam/board.json',import.meta.url)));
const results={};
for(const order of ['same','swap','reverse_list']){
 const board=structuredClone(source);
 if(order==='reverse_list')board.bonds.reverse();
 if(order==='swap')board.bonds=board.bonds.map(([a,b,l])=>[b,a,l]);
 const c=develop(board);let r;
 for(let i=0;i<20;i++)r=c.sense({t:i/10,light:0,velocity:[0,0],ports:{}});
 results[order]={input:r.input,speed:r.speed,angle:(-r.heading*180/Math.PI+360)%360};
}
assert.equal(results.same.angle,results.reverse_list.angle);
assert.deepEqual(results.same.input.map(x=>-x),results.swap.input);
console.log(JSON.stringify(results,null,2));
