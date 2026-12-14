import {discover,original,mirror} from '../docs/ouroboros/learner.js'
import {recode} from '../docs/ouroboros/encoding.js'
const result=[]
for(const inverse of [false,true]) {
  const ask=w=>[...('0000'+w).slice(0,w.length)].map(x=>Number(x)^inverse).join('')
  const r=discover(ask,'child',2,mirror(original),'10000')
  result.push(recode(r))
}
console.log(JSON.stringify(result))
