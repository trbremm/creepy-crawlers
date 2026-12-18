import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Endocrine} from '../volumes/quill_glands.mjs';
import {Pupil} from '../volumes/quill_school.mjs';

const card=JSON.parse(readFileSync(0,'utf8'));
const skills=new Set(['seek','trail','warm','flee']);
const round=v=>Math.round(v*1e7)/1e7;
function run(cut,side,scent,restart=false){
  let q=new Endocrine(card,null,cut);
  const control=cut.off ? new Pupil(card.parent,null,false) : null;
  const trace=[], samples=[];
  let arrival=null, secretion=0;
  for(let t=-22;t<36;t++){
    const x=Array(22).fill(0);
    x[11]=scent;
    if(t>=24) x[5]=.75;
    const body={hunger:.5,cold:.5};
    const dose=[0,0];
    if(t>=0 && t<8) dose[side]=.2+.1*t;
    const result=q.step(x,body,skills,dose);
    if(control){
      assert.equal(control.step(x,body,skills),result);
      assert.deepEqual(q.scores,control.scores);
    }
    const gland=q.organ.state[side];
    const middle=gland.fluid.slice(48,96);
    assert.ok(gland.previous.slice(48,96).every(v=>v===0));
    if(middle.some(v=>v>0)) arrival??=t;
    secretion=Math.max(secretion,...gland.previous);
    if(t===3 && restart) q=new Endocrine(card,JSON.parse(JSON.stringify(q.save())),cut);
    if(t<0) continue;
    trace.push(result);
    if([0,2,7,10,15,23].includes(t)){
      samples.push([t,...['seek','trail','warm'].map(name=>round(q.channels.find(c=>c.name===name).drive.E))]);
    }
  }
  return {arrival,secretion:round(secretion),escape:trace.indexOf('flee')-24,
    trace,samples};
}
const results=[];
for(const scent of [.12,.14,.16]) for(const side of [0,1]){
  const row={scent,side};
  for(const [name,cut] of Object.entries({live:{},off:{off:true},mean:{mean:true},
    fixed:{fixed:true},swap:{swap:true},noTrail:{disconnect:'trail'}})){
    row[name]=run(cut,side,scent);
  }
  assert.deepEqual(row.live,run({},side,scent,true));
  assert.equal(row.live.arrival,1);
  assert.deepEqual(row.live.samples[0],row.off.samples[0]);
  assert.ok(row.live.samples.some((s,i)=>s[2]!==row.noTrail.samples[i][2]));
  results.push(row);
}
// Learn from a small precursor followed by either rising need or relief.
// Transplant only sensitivities into otherwise identical resting copies.
// This isolates the contribution of experience from lingering fluid.
function history(rises,fixed=false){
  const q=new Endocrine(card,null,{fixed});
  for(let epoch=0;epoch<6;epoch++){
    for(const level of [.2,rises ? .85 : 0,0,0]){
      const x=Array(22).fill(0);
      q.step(x,{hunger:level,cold:0},skills,[level,0]);
    }
  }
  return q.organ.state[0].gain;
}
function probe(gain,scent){
  const q=new Endocrine(card);
  q.organ.state[0].gain=gain.slice();
  const trace=[],margin=[];
  for(let t=-22;t<15;t++){
    const x=Array(22).fill(0);
    x[11]=scent;
    const hunger=t===0 ? .2 : 0;
    const action=q.step(x,{hunger,cold:.44},skills,[hunger,0]);
    if(t>=0){
      trace.push(action);
      const scores=Object.fromEntries(q.scores.map(s=>[s.name,s.score]));
      margin.push(round(scores.trail-scores.warm));
    }
  }
  return {trace,margin};
}
const rise=history(true), relief=history(false);
assert.deepEqual(history(true,true),history(false,true));
const paired=[.09,.10,.11,.12,.13].map(scent=>{
  const a=probe(rise,scent), b=probe(relief,scent);
  assert.deepEqual(a.trace.slice(0,1),b.trace.slice(0,1));
  assert.equal(a.margin[0],b.margin[0]);
  return {scent,rise:a,relief:b};
});
console.log(JSON.stringify({results,history:{rise:Math.max(...rise),relief:Math.min(...relief),paired}}));
