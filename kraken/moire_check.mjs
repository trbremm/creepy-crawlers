// Offline investigator only. Reconstruct the frozen exam after process restart.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {hatch} from '../volumes/kraken_fringe.mjs'
const dir=process.argv[2]??'kraken/results/moire-v1'
const read=n=>JSON.parse(readFileSync(dir+'/'+n+'.json'))
const boards=read('boards'), records=read('learning')
assert.equal(records.length,15)
const tau=2*Math.PI
for(const [i,r] of records.entries()){
  const pupil=hatch(boards[Math.floor(i/5)],r.saved)
  let seed=47317
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const fixed=Array.from({length:16},()=>[0,0])
  let correct=0,opens=0
  for(let j=0;j<512;j++){
    const c=rand()*tau,p=tau*((j%64)+.5)/64
    const target=rand()<.5?-1:1
    const noise=Array.from({length:4},()=>rand()<.5?-1:1)
    noise[Math.floor(((r.order*p/tau+.125)%1)*4)]=target
    const mask=pupil.listen([Math.cos(c+p),Math.sin(c+p),Math.cos(c),Math.sin(c)])
    assert.equal(mask.reduce((v,b,k)=>v+b*2**k,0),r.intact.masks[j%64])
    const sound=mask.reduce((v,b,k)=>v+b*noise[k],0)
    correct+=+(pupil.hear(sound).side===target)
    pupil.finish(0)
    opens+=mask.reduce((a,b)=>a+b)
    fixed.forEach((v,m)=>{
      const bits=noise.map((_,k)=>(m>>k)&1)
      const pressure=bits.reduce((a,b,k)=>a+b*noise[k],0)
      const hit=+(Math.sign(pressure*r.saved.turn||-1)===target)
      v[0]+=hit
      v[1]+=hit-.075*bits.reduce((a,b)=>a+b)
    })
  }
  assert.deepEqual([correct,opens],r.intact.stats.slice(0,2))
  assert.equal(opens,r.shuffled.stats[1])
  assert.deepEqual(pupil.save(),r.saved)
  if(r.mode==='normal')console.log(i,r.order,correct,opens,Math.max(...fixed.map(x=>x[0])),Math.max(...fixed.map(x=>x[1])).toFixed(2))
}
for(let i=0;i<3;i++){
  const first=read('reaches'+i), extended=read('extended'+i)
  assert.deepEqual(first.cases,extended.cases)
  assert.equal(extended.rows.length,48)
  for(const [j,row] of extended.rows.entries()){
    const orig=first.rows[j]
    assert.deepEqual({...row,held:orig.held},orig)
    assert.equal(orig.held,Math.min(row.held,80-row.at))
  }
  const bags=['live','replay'].map(arm=>extended.rows.filter(r=>r.arm===arm).map(r=>r.mask.join('')).sort())
  assert.deepEqual(...bags)
  const [,own,twin]=read('rewire')[i]
  assert.deepEqual(own.saved,twin.saved)
}
console.log('Frozen replay, cost and contact checks passed')
