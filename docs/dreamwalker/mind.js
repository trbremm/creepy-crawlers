// Anonymous binary events. Search every Boolean response to (previous, present).
export const histories=['00','01','10','11']
export function infer(rows) {
  return Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
    .filter(rule=>rows.every(({word,t,x,y})=>+rule[2*+(word[t-2]||0)+x]===y))
}
export function separate(rules) {
  return histories.find((_,i)=>new Set(rules.map(r=>r[i])).size>1)
}
export function rebuild(rule) {
  if(!/^[01]{4}$/.test(rule)) throw Error('need one complete table')
  const branch=i=>['pick','x',+rule[i+1],+rule[i]]
  return {s0:'x',y:['pick','~s0',branch(2),branch(0)]}
}
export function examine(probe) {
  const sample=op=>histories.map(w=>probe(w,op).at(-1))
  const sham=sample('sham'), intact=sample('watch'), cut=sample('zero'), restored=sample('watch')
  const key=rows=>rows.map(({x,y,m})=>[x,y,m].join('')).join('/')
  if(key(sham)!==key(intact)||key(intact)!==key(restored)) throw Error('unstable')
  return {sham,intact,cut,restored,rules:infer(intact),injured:infer(cut),
    effects:histories.filter((_,i)=>intact[i].y!==cut[i].y)}
}
export function describe(r) {
  return ({'0101':'flags a lit lamp','0110':'flags a change in either direction','0011':'copies the previous lamp'})[r]||'uses table '+r
}
export function explain(event,report) {
  const {word,t,x,y,m,op}=event
  const options=op==='zero'?report.injured:report.rules
  const rule=options.length===1?options[0]:null
  const previous=+(word[t-2]||0)
  return {event,rule,previous,address:word+' / '+op+' / tick '+t,
    sentence:'At step '+t+' the lamp is '+(x?'on':'off')+' and the alarm '+(y?'rings':'stays quiet')+'.',
    hypothesis:rule?'On the four tested pairs it '+describe(rule)+'.':'No unique one-step rule.',
    equation:rule?rule+'['+previous+x+'] = '+rule[2*previous+x]:'?',
    evidence:'Stored '+(m??'?')+' · observed flag '+y+' · clamping changed '+(report.effects.join(', ')||'no pair')+'.'}
}

// A passive card can ask for more evidence even without authority to intervene.
export function question(intention, events) {
  const alternatives=infer(events)
  const next=separate(alternatives)
  const addresses=events.map(e=>[e.word,e.t,e.op])
  const coverage=histories.map(h=>events.findIndex(e=>
    (e.word[e.t-2]||'0')+e.x===h))
  return {intention,addresses,coverage,alternatives,next,
    test:next?'Try '+next+' from reset. Compare its final flag.':
      alternatives.length?'Try a longer history ending in the same pair.':'Look for a longer memory or a changed rule.',
    verify:'Predict all flags before another run. Score retry separately.'}
}
