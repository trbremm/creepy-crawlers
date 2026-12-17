import {test} from 'node:test';
import assert from 'node:assert/strict';
import {resolve,receive} from './dreamscape_together.mjs';

const ball=(id,x,v)=>({id,p:[x,.1],v:[v,0],r:.036,peers:new Set(),walls:0,restitution:.4});

test('shared IR excludes self and out of range, preserves zero and drops conflicting codes',()=>{
  const rows=[{p:[.04,.1],tx:[1,1,1,1,1]},{p:[.12,.1],tx:null},{p:[.23,.1],tx:[7,0,1,0,0]}];
  assert.equal(receive(rows,0),null);
  rows[1].tx=[0,1,0,0,0];
  assert.deepEqual(receive(rows,0),[0,1,0,0,0]);
  rows[2].p=[.195,.1];
  assert.deepEqual(receive(rows,0),[null,1,1,0,0]);
  rows[2].tx[0]=0;
  assert.deepEqual(receive(rows,0),[0,1,1,0,0]);
});

test('equal shells transfer momentum only while closing',()=>{
  const a=ball(0,.1,.02),b=ball(1,.171,0);
  resolve([a,b]);
  assert(a.peers.has(1)&&b.peers.has(0));
  assert(b.v[0]>a.v[0]);
  assert(Math.abs(a.v[0]+b.v[0]-.02)<1e-12);
  assert(Math.abs(b.p[0]-a.p[0]-.072)<1e-12);
  const c=ball(0,.1,-.02),d=ball(1,.171,.02);
  resolve([c,d]);
  assert(!c.event&&!d.event);
  assert.equal(c.v[0],-.02);
});

test('three shells against a wall leave no overlap',()=>{
  const balls=[ball(0,.036,0),ball(1,.107,-.01),ball(2,.178,-.02)];
  resolve(balls);
  assert(balls[0].p[0]>=.036);
  for(let i=1;i<3;i++)assert(balls[i].p[0]-balls[i-1].p[0]>=.072-1e-9);
});
