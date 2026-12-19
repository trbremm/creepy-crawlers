import {test} from 'node:test';
import assert from 'node:assert/strict';
import {roll} from './dreamscape.mjs';
import {exposure} from './dream_dna.mjs';
import {landscape} from './dreamscape_school.mjs';

// Fixed motor fixture isolates world mechanics from learning.
function trace(challenge,speed=0){
  const widths={ring_memory:1,velocity:2,acceleration:2,speed:1,applied_roll:2,
    accelerometer:3,gyroscope:3,ir:4};
  const ports=Object.fromEntries(Object.entries(widths).map(([k,n])=>[k,{scale:Array(n)}]));
  const brain={save:()=>({}),sense:p=>{
    assert.deepEqual(Object.keys(p).sort(),['light','ports','t','velocity']);
    return {memory:[0],heading:0,speed};
  }};
  const probe=exposure(challenge),packets=[];
  const light=challenge==='blackout'||challenge==='reversal';
  const position=challenge==='pressure'?[.04,.115]:[.15,.115];
  roll(brain,null,6141,light?5:0,{body:{ports}},true,frame=>{
    probe.add(frame);
    packets.push(frame.input);
  },179,false,null,{position,challenge,surface:landscape(6141,0,[0,0])});
  return {packets,...probe.report()};
}

test('light vanishes for six seconds and the reversed lamp retraces samples',()=>{
  const black=trace('blackout'),turn=trace('reversal');
  assert.equal(black.first,60);
  assert(black.packets[59].light>0&&black.packets[120].light>0);
  assert(black.passed&&turn.passed);
  for(let i=0;i<89;i++)assert.equal(turn.packets[i].light,turn.packets[178-i].light);
});

test('gusts and continuous wind alter velocity. Wall push reaches contact then stops',()=>{
  for(const name of ['gusts','crosswind','pressure']){
    const t=trace(name);
    assert(t.passed,name);
    assert(t.packets.some(p=>Math.hypot(...p.velocity)>0));
    if(name==='pressure')assert.equal(t.second,119);
  }
  assert.throws(()=>exposure('invented'));
});

test('motion required to experience drag, and both ground types for patches',()=>{
  for(const name of ['drag','patches']){
    assert(!trace(name).passed);
    assert(trace(name,.021).passed);
  }
});
