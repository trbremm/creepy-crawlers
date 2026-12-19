import {readFileSync} from 'node:fs'
import {reflex} from '../volumes/ouro_reflex.mjs'
const {board,jobs}=JSON.parse(readFileSync(0,'utf8'))
console.log(JSON.stringify(jobs.map(({train,exam,saved,mode})=>{
  const pupil=reflex(board,saved,mode)
  if(train){
    for(const [tokens,target] of train)pupil.trial(tokens,target)
    return pupil.save()
  }
  return exam.map(tokens=>pupil.trial(tokens))
})))
