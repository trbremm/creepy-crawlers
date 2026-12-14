import {discover,execute} from './learner.js'
function world(name,word) {
  if(name==='inverse') return [...world('long',word)].map(x=>1-x).join('')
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

import {changes,compose,challenge} from './alarm.js'
import {recode} from './encoding.js'

export function retry(name,arm,word,mode,compact) {
  const echo=discover(w=>world('echo',w)).genome
  const alarm=compose(echo.split,echo.cells,changes).fits[0].cells
  const {tick,flags,response,after}=challenge(w=>world(name,w),alarm,mode,word,arm)
  const event=after.events.at(-1)
  const genome={...event.genome,cells:compact?recode(after).cells:event.genome.cells}
  const reason=tick?'Spent the one retry at step '+tick+'.':'No retry fired.'
  return {...event,genome,kind:'Retry',note:'Lamp '+response+' · alarm '+flags+'. '+reason+
    ' '+after.trace.map(t=>'Ask '+t.x+t.s+'.').join(' ')}
}
