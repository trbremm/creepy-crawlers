// Frozen body. Only a sampled action's payment enters the learner.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
import {listener} from '../volumes/kraken_listen.mjs'
const folder=process.argv[2]
const read=name=>JSON.parse(readFileSync(folder+'/'+name+'.json'))
const slow=process.argv[3]==='slow'
const dest=folder+(slow?'/slow':'/practice')
mkdirSync(dest,{recursive:true})
for(let i=0;i<3;i++){
  const exam=read('exam'+i)
  const {board}=read('pupil'+i)
  const {schools}=read('school'+i)
  const saved=[]
  for(const [which,state] of schools.entries()){
    const rows=exam.rows.filter(r=>r.sham===!!which)
    const inputs=r=>[[{}, {channel:{drive:8*Math.atanh(r.signal)}}],r.fee]
    const pupil=listener(board,state.saved)
    let seed=12771+i
    const snapshots=[]
    for(let epoch=4;epoch<64;epoch++){
      const deck=rows.filter(r=>r.shift===0)
      while(deck.length){
        seed=(Math.imul(seed,1664525)+1013904223)>>>0
        const r=deck.splice(Math.floor(seed*deck.length/4294967296),1)[0]
        const {ask}=pupil.ask(...inputs(r),true)
        pupil.finish(1-r[ask?'paid':'skip'][3],true)
      }
      if(slow&&epoch>=32)snapshots.push(pupil.save().weights)
    }
    const checkpoint=pupil.save()
    if(slow){
      checkpoint.weights=checkpoint.weights.map((row,j)=>row.map((_,k)=>
        snapshots.reduce((sum,w)=>sum+w[j][k],0)/snapshots.length))
    }
    assert.equal(checkpoint.rounds,2048)
    saved.push(checkpoint)
    const restored=listener(board,checkpoint)
    const witness=slow?listener(board,checkpoint):pupil
    for(const row of rows){
      const d=restored.ask(...inputs(row),false)
      assert.deepEqual(d,witness.ask(...inputs(row),false))
      assert.ok(Math.abs(d.signal-row.signal)<1e-12)
      row.ask=d.ask
      row.loads=d.loads
      witness.finish(0,false)
      restored.finish(0,false)
    }
  }
  writeFileSync(dest+'/exam'+i+'.json',JSON.stringify({...exam,saved})+'\n')
}
