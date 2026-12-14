import {pair,instrument,flags,retry,fits} from '../docs/dreamwalker/eye.js'
import {examine,describe,separate,infer,rebuild} from '../docs/dreamwalker/mind.js'
import {execute} from '../docs/ouroboros/learner.js'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const probes=pair.map(b=>instrument(b,'grey',true))
const control=pair.map(b=>flags(instrument(b)('01')))
const packets={D:'On 01 both give '+control.join(' and ')+'. Both seem to follow the lamp.'}
function save(){writeFileSync('dreamwalker/packets.json',JSON.stringify(packets,null,2)+'\n')}
save()
if(process.argv.includes('--control')) process.exit()
const reports=probes.map(examine)
const host='Host supplies cold resets, search probes and one retry on first flag strictly after tick 1.'
const rows=reports.map(r=>r.rules[0])
const witness=separate(rows)
const make=f=>reports.map((r,i)=>'PQ'[i]+' '+f(r,i)).join('. ')+'. '+host
packets.A=make((r,i)=>'x → [one step, cold 0] → m. flag ← '+JSON.stringify(pair[i].y))+' x is lamp, ~s0 means m, pick(test,high branch,low branch).'
packets.B=make(r=>'lamp pairs 00 01 10 11 → final flags '+r.rules[0]+', '+describe(r.rules[0])+' (prior initially dark)')
packets.C=make(r=>'previous (initially 0), current → flag '+r.rules[0]+' in 00 01 10 11 order. It '+describe(r.rules[0])+'. Zero storage → '+r.injured[0]+', restore → '+r.rules[0])
save()
console.log(packets,witness)
writeFileSync('dreamwalker/probes.json',JSON.stringify({reports,witness,fits},null,2)+'\n')
assert.throws(()=>instrument(pair[1],'white')('1','zero'))
assert.equal(instrument(pair[1])('1')[0].m,undefined)
assert.equal(infer(instrument(pair[1])('01')).length,4)
for(let i=0;i<2;i++) for(let n=2;n<512;n++){
  const w=n.toString(2).slice(1)
  for(const op of ['watch','zero']){
    const events=probes[i](w,op)
    const expected=[...w].map((x,t)=>+x^(i&&op==='watch'?+(w[t-1]||0):0)).join('')
    assert.equal(flags(events),expected)
    assert.equal(execute(rebuild(rows[i]),w,op==='zero'),expected)
    assert.equal(retry(events),expected.slice(1).indexOf('1')<0?0:expected.slice(1).indexOf('1')+2)
  }
}
import {question} from '../docs/dreamwalker/mind.js'
const cards=pair.map(b=>{
  const watch=instrument(b)
  const initial=question('When do the flags differ?',watch('01'))
  assert.equal(initial.next,'10')
  const later=question(initial.intention,[...watch('01'),...watch(initial.next)])
  assert.equal(later.alternatives.length,2)
  return {initial,later}
})
assert.equal(question('Can one beat suffice?',[
  {word:'00',t:2,x:0,y:0},{word:'100',t:3,x:0,y:1}
]).alternatives.length,0)
writeFileSync('dreamwalker/cards.json',JSON.stringify(cards,null,2)+'\n')
