/** Offline school planner. Only training observations enter. No animal state. */
import Hive from '../docs/recursive-hive/core.js';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';

const models=[0,1,2,3,4,5,6,7,8]; // minimal failing combination, or none (8)
const predict=(cause,mask)=>cause!==8 && (cause&mask)===cause;
const children=m=>[1,2,4].filter(bit=>bit&m).map(bit=>m^bit);

export function plan(rows,review=false){
  assert(Array.isArray(rows)&&rows.length<=(review?8:6));
  const examples=rows.map(({mask,places,stalls})=>{
    assert([mask,places,stalls].every(Number.isInteger)&&mask>=0&&mask<=7&&
      places>=1&&places<=180&&stalls>=0&&stalls<=180);
    return {input:mask,observed:places<8||stalls>12};
  });
  return investigateRooms(examples,review);
}

export function investigateRooms(examples,review=false){
  assert(examples.length<=(review?8:6));
  for(const {input,observed} of examples)
    assert(Number.isInteger(input)&&input>=0&&input<8&&typeof observed==='boolean');
  const seen=new Map(examples.map(e=>[e.input,e.observed]));
  const paths=new Map();
  // Descend through observed weak prerequisites before asking about siblings.
  function visit(m,path){
    const chain=[...path,m];
    if(!seen.has(m)){
      if(!paths.has(m))paths.set(m,chain);
    }else if(seen.get(m)){
      for(const child of children(m))visit(child,chain);
    }
  }
  visit(7,[]);
  // If the target passed or the frontier is exhausted, test remaining factors.
  for(const m of [1,2,4,3,5,6])if(!seen.has(m)&&!paths.has(m))paths.set(m,[7,m]);
  const answer=Hive.investigate({models,examples,probes:[...paths.keys()],predict});
  if(review)return {...answer,next:null,path:[],reason:'review'};
  const n=examples.length;
  const fixed=n===0?0:n===1||n===5?7:n===6?null:undefined;
  const next=fixed===undefined?(answer.ask??paths.keys().next().value??7):fixed;
  return {...answer,next,path:next===null?[]:paths.get(next)??[next],
    reason:fixed!==undefined?'schedule':answer.ask===null?'coverage':'disagreement'};
}
// Remove unrelated conditions first, then rebuild from a simpler prerequisite.
export function rebuild(rows){
  const review=plan(rows,true);
  if(rows.length!==8||new Set(rows.map(r=>r.mask)).size!==8||
     review.status!=='resolved'||![1,2,3,4,5,6,7].includes(review.candidates[0]))
    return {status:'open',schedule:null};
  const cause=review.candidates[0];
  function ladder(m){
    if(!m)return [0];
    const options=children(m);
    const child=options.find(k=>(k&cause)===cause)??options.at(-1);
    return [...ladder(child),m];
  }
  return {status:'proposed',cause,schedule:[...ladder(7),7,7]};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)
{
  const rows=JSON.parse(readFileSync(0,'utf8'));
  console.log(JSON.stringify(process.argv[2]==='guest'?investigateRooms(rows):process.argv[2]==='rebuild'?rebuild(rows):plan(rows,process.argv[2]==='review')));
}
