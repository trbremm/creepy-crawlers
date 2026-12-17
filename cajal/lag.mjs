// Restore the learned contact bank. The report probability is deterministic.
import {readFileSync} from 'node:fs';
import {develop} from '../volumes/cajal.mjs';
const json=p=>JSON.parse(readFileSync(p,'utf8'));
const boards=json(0);
const pupils=json('kraken/results/curiosity-v1/cajal-cross.json');
const tape=json('kraken/results/curiosity-v1/cross.json')[6][1].slice(510,534);
const brain=boards.map((board,i)=>{
  const saved=develop(board).save();
  saved.report=pupils[i].paired.weights;
  return develop(board,saved);
});
const scores=Array.from({length:24},(_,lag)=>{
  let total=0;
  tape.forEach(([x],j)=>{
    for(const eye of brain){
      eye.probe();
      eye.report([x,tape[(j+lag)%24][1]]);
      total+=eye.finish(0).report.probability;
    }
  });
  return total/(24*brain.length);
});
console.log(JSON.stringify({tape,scores}));
