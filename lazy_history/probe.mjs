import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {compile, listen} from './listener.mjs'

const {rows, schedule} = JSON.parse(readFileSync(0,'utf8'))
const gene = compile(rows)
function trial(history, reply, pulse, pad, eager=false, cut=false) {
  const events = []
  let path = ''
  const result = listen(gene, i => {
    path += 'abcde'[i]
    return cut && i===4 ? 0 : history[i]
  }, () => {events.push('ask'); return reply},
     () => {events.push('pulse'); return pulse}, pad, eager)
  assert.deepEqual(events,result.buy ? ['ask','pulse'] : ['pulse'])
  assert.equal(new Set(path).size,path.length)
  return {...result, path}
}

const cases = []
for (let q=0; q<32; q++) {
  const word = q.toString(2).padStart(5,'0')
  const h = [...word].map(Number)
  for (const reply of [0,1]) for (const pulse of [0,1]) for (const pad of [0,1]) {
    const cut = trial(h,reply,pulse,pad,false,true)
    const full = trial(h,reply,pulse,pad,true)
    const actual = trial(h,reply,pulse,pad)
    assert.equal(full.path,'abcde')
    for (const k of ['buy','door','requests']) assert.equal(actual[k],full[k])
    cases.push({word,reply,pulse,pad,cutBuy:cut.buy,...actual})
  }
}

function replay(pad) {
  let history = [0,0,0,0,0], last = 0, miss = null
  return schedule.map(([reply,truth,report]) => {
    if (miss !== null) history = [...history.slice(1),last ^ miss]
    const row = trial(history,reply,truth ? reply : 1,pad)
    last = row.door
    miss = report ? last ^ truth : null
    return {...row,word:history.join('')}
  })
}
console.log(JSON.stringify({gene,cases,traces:[replay(0),replay(1)]}))
