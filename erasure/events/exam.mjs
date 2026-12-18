// Test only. The runtime sees arrivals and a validated sheet, never
// the expected answer, clock, query boundary, role or school.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {events} from './event_sheet.mjs'

const models=JSON.parse(readFileSync(0,'utf8'))
function exam({board,copy},arm){
  const tissue=structuredClone(board)
  if(arm==='cut')delete tissue.inhibition
  if(arm==='silent')tissue.motor.fill(0)
  if(arm==='swap')tissue.inhibition=tissue.inhibition.map(i=>5-i)
  const freeze=arm==='untrained'
  const b=events(tissue,'selected')
  const rows=[]
  for(const filler of [2,3])for(const cue of [0,1]){
    const prefix=events(tissue,'selected',b.save())
    prefix.arrival(cue,freeze)
    prefix.arrival(filler,freeze)
    const forks=[]
    for(const n of [1,9,10,11,12]){
      let reader=events(tissue,'selected',prefix.save())
      const plain=events(tissue,'selected',prefix.save())
      for(let j=1;j<=11;j++){
        const token=j<n?filler:null
        for(let g=0;g<(j+cue)%5;g++)reader.arrival(null)
        reader.arrival(token,freeze)
        plain.arrival(token,freeze)
        if(j===5)reader=events(tissue,'selected',JSON.parse(JSON.stringify(reader.save())))
      }
      plain.arrival(5-filler,freeze)
      reader.arrival(5-filler,freeze)
      assert.deepEqual(reader.save(),plain.save())
      assert.equal(reader.motor(),plain.motor())
      if(freeze)assert.equal(reader.guess(),null)
      forks.push(reader.motor())
    }
    const role=filler===copy?'copy':'count'
    const correct=forks.map((pick,i)=>pick===(role==='copy'?cue:Number(i>0)))
    rows.push({role,cue,forks,both:correct.slice(1).filter(ok=>ok&&correct[0]).length})
  }
  return rows
}
console.log(JSON.stringify(models.map(m=>Object.fromEntries(
  ['selected','cut','swap','silent','untrained'].map(arm=>[arm,exam(m,arm)])))))
