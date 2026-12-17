import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {develop} from '../volumes/cajal.mjs';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const board=JSON.parse(readFileSync(0,'utf8'));
const records=JSON.parse(readFileSync(process.argv[2],'utf8'));
const delay=Number(process.argv[3]??12);
const train=[],test=[];
let rng=board.gene.seed+1000;
function shuffle(list){
  for(let i=list.length-1;i>0;i--){
    rng=(Math.imul(1664525,rng)+1013904223)>>>0;
    const j=Math.floor((i+1)*rng/4294967296);
    [list[i],list[j]]=[list[j],list[i]];
  }
  return list;
}
for(const [layout,pair] of records.entries()){
  for(const [condition,tape] of pair.entries()){
    for(const start of layout<6?[250]:[510,710]){
      const group=[];
      for(let i=0;i<24;i++)for(let shift=0;shift<2;shift++){
        group.push({layout,condition,x:tape[start+i][0],y:tape[start+(i+delay*shift)%24][1],shift});
      }
      for(const field of ['x','y']){
        const values=s=>group.filter(t=>t.shift===s).map(t=>t[field]).sort((a,b)=>a-b);
        assert.deepEqual(values(0),values(1));
      }
      (layout<6?train:test).push(...group);
    }
  }
}
shuffle(train);shuffle(test);
const wrong=shuffle(train.map(t=>t.shift));
const results={gene:board.gene,lessons:train.length,blind:test.length};
for(const key of ['paired','left','right','shuffled','reverse','frozen']){
  let pupil=develop(board);
  function trial(t,label){
    pupil.probe();
    const answer=pupil.report([key==='right'?0:t.x,key==='left'?0:t.y]);
    pupil.finish(label===null?0:answer===label?1:-1,{freezeProbe:true});
    return answer;
  }
  if(key!=='frozen'){
    train.forEach((t,i)=>trial(t,key==='shuffled'?wrong[i]:t.shift^Number(key==='reverse')));
  }
  const weights=pupil.save();
  const read=()=>test.map(t=>trial(t,null));
  const answers=read();
  if(key==='paired'){
    pupil=develop(board,structuredClone(weights));
    assert.deepEqual(read(),answers);
  }
  const scores=Array(6).fill(0);
  test.forEach((t,i)=>scores[2*(t.layout-6)+t.condition]+=Number(answers[i]===t.shift));
  results[key]={scores,correct:scores.reduce((a,b)=>a+b),weights:weights.report};
}
assert.equal(attempts,0);
console.log(JSON.stringify(results));
