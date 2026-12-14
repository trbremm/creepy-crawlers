import {grow} from '../docs/ouroboros/learner.js'
import {readFileSync} from 'node:fs'

// Encode 3 word IDs (nine bits) as the state pins and x of a lookup table.
// Use only the output tree. There is no recurrent state in this reader.
const codes=JSON.parse(readFileSync(0,'utf8'))
const pins=Object.fromEntries(Array.from({length:8},(_,i)=>['~s'+i,'p'+i]))
pins.x='p8'
function bind(t){
  if(Array.isArray(t)) return ['pick',...t.slice(1).map(bind)]
  return pins[t]??t
}
const cells={}
for(let k=0;k<3;k++){
  const table=Array.from({length:256},(_,q)=>[0,1].map(x=>[0,(codes[2*q+x]>>k)&1]))
  cells['y'+k]=bind(grow(table).y)
}
console.log(JSON.stringify(cells))
