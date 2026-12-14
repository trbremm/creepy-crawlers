import {discover,execute,mirror,original} from './learner.mjs'

export function changes(word) {
  return [...word].map((x,i)=>original(+x,i?+word[i-1]:0)).join('')
}
function bind(t,env) {
  return Array.isArray(t)?['pick',...t.slice(1).map(x=>bind(x,env))]:env[t]??t
}
export function compose(split,echo,ask) {
  const examples=['001','110'].map(w=>[w,ask(w)])
  const {y,...state}=echo
  const sources=[0,1,'x',y]
  const fits=[]
  for(const a of sources) for(const b of sources) {
    const cells={...state,y:bind(split,{a,b})}
    if(examples.every(([w,r])=>execute(cells,w)===r)) fits.push({a,b,cells})
  }
  return {examples,fits}
}
export function challenge(ask,alarm,mode,word='100000',arm='child') {
  const part=mirror(original)
  const before=discover(ask,arm,2,part)
  const response=ask(word)
  const prediction=execute(before.genome.cells,word)
  const flags=mode==='raw'||mode==='rescue'?changes(response):
    mode==='error'?[...response].map((x,i)=>original(x,prediction[i])).join(''):
    mode==='cutSplit'?'0'.repeat(word.length):execute(alarm,response,mode==='cutEcho')
  const tick=flags.indexOf('1',1)+1
  const after=tick?discover(ask,arm,2,part,word.slice(0,tick)):before
  return {response,prediction,flags,tick,after}
}
