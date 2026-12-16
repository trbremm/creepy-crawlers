import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {contact,encode,scenery} from './prism_arena.mjs';
import {DEFAULT} from '../docs/sphero/twin.mjs';
const a={p:[0,0],v:[1,0],r:DEFAULT.radius},b={p:[.07,0],v:[-1,0],r:DEFAULT.radius};
assert.ok(contact(a,b,false));
assert.ok(Math.abs(a.v[0]+.42)<1e-10&&Math.abs(a.v[0]+b.v[0])<1e-10);
assert.equal(encode([0,0,0,0,0]),null);
assert.deepEqual(encode([0,0,0,1,0]),[0,0,0,1,0]);
assert.deepEqual(encode([255,0,0,1,0]),[7,0,0,1,0]);
for(let seed=1601;seed<=1606;seed++){
  const rows=JSON.parse(readFileSync(new URL('../frankenbolt-prism-arena/'+seed+'.json',import.meta.url)));
  assert.equal(rows.length,180);
  for(const {k,row} of rows){
    for(const [i,ball] of row.entries()){
      assert.equal(ball.rx,rows[k-1]?.row[1-i].tx?.[0]??null);
      assert.ok(ball.p.every((x,j)=>x>=.035998&&x<=[.62,.42][j]-.035998));
      for(const s of scenery(k/10,seed*2.39996323%(2*Math.PI))){
        assert.ok(Math.hypot(...s.p.map((x,j)=>x-ball.p[j]))>=.035998+s.r);
      }
    }
    assert.ok(Math.hypot(...row[0].p.map((x,j)=>x-row[1].p[j]))>.071997);
  }
}
