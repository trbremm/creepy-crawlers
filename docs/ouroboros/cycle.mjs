import {discover,execute} from './learner.mjs'
function world(name,word) {
  if(name==='parity') {
    let q=0
    return [...word].map(x=>q^=+x).join('')
  }
  const lag={wire:0,echo:1,deep:2,long:4}[name]
  return ('0'.repeat(lag)+word).slice(0,word.length)
}
export function demo(name,arm='child') {
  return discover(w=>world(name,w),arm).events
}
export function test(name,genome,word,damage=false) {
  return {expected:world(name,word),actual:execute(genome.cells,word,damage)}
}
