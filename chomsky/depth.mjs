/** Run from repo root with node chomsky/depth.mjs. */
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {develop} from '../volumes/chomsky.mjs';

const boards = JSON.parse(execFileSync('python', ['-c',
  'import json,mendel.chomsky as c; print(json.dumps([c.grow(c.write(s)) for s in (11,29,47)]))']));
const sink = 5;
const reference = [[1,5],[2,0],[3,1],[4,2],[5,3],[5,5]];

function learn(board, withhold) {
  const pupil = develop(board);
  for (let epoch=0; epoch<26; epoch++) {
    reference.forEach((row,q) => row.forEach((target,t) => {
      // Freeze just the missing update. All other presentations stay in order.
      pupil.practice(q,t,a => a===target ? 1 : -1, withhold && q===4 && t===1);
    }));
  }
  const saved = pupil.save();
  // Extract the entire deterministic transition function from identical snapshots.
  // The host carries only q. Unassigned motors go to the reject state.
  return reference.map((row,q) => row.map((_,t) =>
    Math.min(sink, develop(board,saved).practice(q,t,()=>0,true))));
}

function run(table,word) {
  let q=0;
  for (const c of word) q=table[q][Number(c===')')];
  return q;
}

function score(table) {
  let boundedErrors=0, falseAccept=0, falseReject=0, valid=0, first=null;
  for (let i=1; i<8192; i++) {
    const word=i.toString(2).slice(1).replaceAll('0','(').replaceAll('1',')');
    const stack=[];
    let peak=0, ok=true;
    for (const c of word) {
      if (c==='(') stack.push(c);
      else if (!stack.pop()) { ok=false; break; }
      peak=Math.max(peak,stack.length);
    }
    ok=ok && !stack.length;
    const accept=run(table,word)===0;
    valid+=Number(ok);
    boundedErrors+=Number(accept!==(ok && peak<=4));
    falseAccept+=Number(accept && !ok);
    falseReject+=Number(!accept && ok);
    if (accept!==ok) first ??= word;
  }
  const wrong=[];
  reference.forEach((row,q)=>row.forEach((target,t)=>{
    if (table[q][t]!==target) wrong.push([q,t,table[q][t]]);
  }));
  return {wrong,valid,boundedErrors,falseAccept,falseReject,first};
}

assert.equal(score(reference).boundedErrors,0);
assert.equal(run(reference,'((((('),run(reference,'(((((('));
console.log('reference',JSON.stringify(score(reference)));
for (const board of boards) {
  for (const omit of [false,true]) {
    const table=learn(board,omit);
    console.log(board.gene.seed,omit?'withheld':'full',JSON.stringify(score(table)));
  }
}
