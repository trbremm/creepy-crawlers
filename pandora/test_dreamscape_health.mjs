import test from 'node:test';
import assert from 'node:assert/strict';
import {packet,rollInput,landInput,waterInput,changes,rest} from './dreamscape_health.mjs';
import {grownHead} from '../docs/pillbug/grown.mjs';
import L from '../kraken/lab.cjs';

const p=packet({velocity:[.036,0],acceleration:[0,9.80665]},0,35,[0,0],.036,null);
const ports=Object.fromEntries(Object.entries(p.ports).map(([k,scale])=>[k,{scale}]));
const board={body:{ports},delay:{ports:[['light',[1]],['extra',[1]]]}};

test('level fixture has explicit units and rejects missing ports including new delay inputs',()=>{
  assert.deepEqual(p.ports.accelerometer,[0,1,1]);
  assert(Math.abs(p.ports.gyroscope[1]-180/Math.PI)<1e-10);
  assert.throws(()=>rollInput(p,board),/extra/);
  const known={body:{ports}};
  rollInput(p,known);
  for(const name of Object.keys(ports)){
    const missing=structuredClone(p);
    delete missing.ports[name];
    assert.throws(()=>rollInput(missing,known),new RegExp(name));
  }
  assert.throws(()=>rollInput({...p,light:NaN},known),/light/);
  assert.throws(()=>rollInput({...p,ports:{...p.ports,accelerometer:[0,0]}},known),/accelerometer/);
  assert.throws(()=>changes({},{},['rings']),/Missing memory/);
});

test('a rest counter cannot substitute for map replay',()=>{
  const memory={alignment:{rests:0,pending:[1]},adaptive:{sheet:{rests:0}}};
  assert.throws(()=>rest({dream:()=>[1],save:()=>memory},memory),/map rest/);
});

test('pillbug retouch grows a strip whose contents turn the next step',()=>{
  const b={energy:.7,need:.9,curl:0,moved:.01,speed:.1,tilt:0,turned:0,rolling:false,accel:[0,0]};
  const s={scent:.5,cover:0,contact:0,gradient:[1,0],tips:[0,0],whiskers:[0,0,0,0]};
  landInput(s,b);
  for(const key of Object.keys(s))assert.throws(()=>landInput({...s,[key]:null},b));
  for(const key of Object.keys(b))assert.throws(()=>landInput(s,{...b,[key]:null}));
  const a=grownHead(), control=grownHead({grow:false});
  const press={...s,whiskers:[0,1,0,0]};
  for(const head of [a,control])for(const x of [press,s,press])head.step(x,b);
  assert(a.memory().cells>control.memory().cells);
  assert.notEqual(a.step(s,b).steer,control.step(s,b).steer);
  assert.deepEqual(grownHead({memory:a.memory()}).memory(),a.memory());
});

test('each kraken needs statocyst feedback for its own sign and reads it after restart',()=>{
  const signs=[];
  for(const axis of ['plain','mirrored']){
    const [body,brain]=L.make({axis});
    const s=L.K.senseOf(body,[],.9);
    waterInput(s,body.plan.arms,L.K.KC.NEYE);
    for(const key of ['eye','skin','held','energy','statocyst'])
      assert.throws(()=>waterInput({...s,[key]:null},body.plan.arms,L.K.KC.NEYE));
    const [other,cut]=L.make({axis,cut:{statocyst:true}});
    L.K.day(body,brain,171217,{secs:18});
    L.K.day(other,cut,171217,{secs:18});
    assert.equal(cut.gain,0);
    const belief=brain.memory().belief;
    signs.push(belief.sign);
    const [,copy]=L.make({axis,belief});
    assert.equal(copy.gain,brain.gain);
    assert.notEqual(copy.gain,0);
    const [,opposite]=L.make({axis,belief:{...belief,sign:-belief.sign}});
    assert.equal(copy.gain,-opposite.gain);
  }
  assert.equal(signs[0],-signs[1]);
});
