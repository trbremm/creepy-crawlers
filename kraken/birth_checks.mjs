import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import routes from '../mendel/kraken_routes.cjs'
import {extend,hear,compare,listener} from '../volumes/kraken_birth_choice.mjs'

// A component check only. No motor scores or choice training.
const read=name=>JSON.parse(readFileSync(new URL('./results/'+name,import.meta.url)))
const gene=read('birth-v1/genome.json')
const g=routes.read(gene).plasticity.routes
assert.equal(g.depth,17)
assert.throws(()=>routes.read({...gene,orders:[1,1]}))
assert.throws(()=>routes.read({...gene,winner:7}))
assert.ok(routes.read({...gene,version:6}).plasticity.routes.sprout)
const phases=Array.from({length:35},(_,i)=>hear(g,Array.from({length:i+2},(_,j)=>+(j===0||j===i+1))))
const subset=phases.filter((_,i)=>(i+1)%5&&![2,4,8,11,24,27,31,33].includes(i+1))
const dark=xs=>xs.map(phase=>({phase,sign:-1}))
const even=extend(dark(phases),g.depth)
const biased=extend(dark(subset),g.depth)
assert.ok(Math.hypot(...even.weights)<1e-12)
assert.equal(biased.sites.length,10)
console.log('constant light association, full cycle / training gaps',
            Math.hypot(...even.weights),Math.hypot(...biased.weights))
for(let i=0;i<3;i++){
  const board=read('birth-v1/policy'+i+'.json').board
  const live=compare(board)
  const cut=compare(board,true)
  const recovered=[]
  for(let n=1;n<=17;n++){
    const rows=phases.map((phase,j)=>({phase,sign:Math.sign(Math.sin(2*Math.PI*n*(j+1)/35+.17))}))
    const ear=extend(rows,g.depth,live)
    assert.deepEqual(ear,extend(rows,g.depth,'bank'))
    assert.equal(extend(rows,g.depth,cut).sites.length,0)
    recovered.push(ear.sites.length+1)
  }
  console.log('founder',i,recovered)
  assert.deepEqual(recovered,Array.from({length:17},(_,j)=>j+1))
}

// Replay only the recorded sensor, action and feedback stream. Require
// identical exploratory choices before crediting the saved weights.
const hits=[0,0]
for(let i=0;i<3;i++){
  const {board}=read('birth-mixed/policy'+i+'.json')
  const {practice,exams,weights}=read('birth-mixed/result'+i+'.json')
  const gate=listener(board)
  const initial=gate.save()
  for(const [j,,,price,a,ok] of practice){
    assert.equal(gate.choose(price,true,exams[j].signals).choice,a)
    gate.finish(ok-(a?price:0),true)
  }
  assert.deepEqual(gate.save(),weights)
  const choices=state=>exams.flatMap(r=>r.decisions.map(t=>
    listener(board,state).choose(t.price,false,r.signals).choice))
  const after=choices(weights)
  assert.deepEqual(after,exams.flatMap(r=>r.decisions.map(t=>t.choice)))
  console.log('before and after',i,choices(initial).join(''),after.join(''))
  const panels=read('birth-v1/result'+i+'.json')
  const optimum=panels.flatMap((p,j)=>exams[j].decisions.map(({price})=>{
    const values=p.scores.slice(0,3).map((count,a)=>count-(a?price*16:0))
    return values.indexOf(Math.max(...values))
  }))
  for(const [j,actions] of [choices(initial),after].entries())
    hits[j]+=actions.filter((a,k)=>a===optimum[k]).length
}
console.log('optimal out of 24, before and after',hits)
