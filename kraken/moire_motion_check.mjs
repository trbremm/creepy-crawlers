import {sea,reset,records,dir,boards,read,field,tau,angles,run} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const i=Number(process.argv[3]??0),record=records.filter(r=>r.order===2)[i]
const rows=[]
for(const cut of [{},{shift:225},{shift:450},{shift:675}]){
  reset(i,[])
  const frames=[]
  const score=run(i,record,cut,frames,900,.18,7)
  if(!cut.shift){
    assert.deepEqual(score,read(dir+'/live'+i+'.json')[0].score)
    assert.deepEqual(frames,read(dir+'/movie'+i+'.json').frames)
  }
  rows.push({cut,score})
  console.log(i,cut,score.net)
}
writeFileSync(dir+'/shift'+i+'.json',JSON.stringify(rows)+'\n')
sea.close()
