/** Independent phasor check for the exact quarter-turn pressure reader. */
import assert from 'node:assert/strict';
import {receivePressure as read} from '../../../docs/tentacle/pressure-join.mjs';

function reference(p,site,peak,orientation,phase) {
  let best=peak, score=p[site];
  for(const k of [site-1,site+1]) {
    if(k<0 || k>=p.length) continue;
    const phi=phase+(k-site-orientation)*Math.PI/2;
    const value=p[k]*((Math.cos(phase)+Math.cos(phi))**2+(Math.sin(phase)+Math.sin(phi))**2);
    if(value>score+1e-10) {best=k;score=value;}
  }
  return best;
}
let tests=0;
for(const left of [0,.1,.2,.24,.25,.26,.8,1,2]) for(const right of [0,.1,.2,.24,.25,.26,.8,1,2]) {
  const p=[left,1,right];
  for(const axis of [-1,1]) {
    const selected=read(p,1,1,axis);
    for(const phase of [0,.37,1.71,Math.PI]) {
      assert.equal(selected,reference(p,1,1,axis,phase));
      tests++;
    }
    assert.equal(read([...p].reverse(),1,1,-axis),2-selected);
    assert.equal(read(p,1,1,axis*(-1)*(-1)),selected);
  }
}
assert.equal(read([1,1,1],1,1),2);
assert.equal(read([1,1,1],1,1,-1),0);
assert.equal(read([1,1,1],1,1,0),1);
assert.equal(read([1,1,1],2,2),2);
assert.equal(read([1,1,1],0,0,-1),0);
assert.equal(read([0,0,0],1,1),1);
assert.equal(read([0,1,.21],1,1),1);
assert.equal(read([0,1,.26],1,1),2);
assert.equal(read([1,0,0],1,0),0);
console.log(tests,'phasor decisions plus mirror, seam, tie, gap and boundary controls passed');
