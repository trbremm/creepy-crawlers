import {readFileSync} from 'node:fs'
import {field} from '../volumes/ouro_scope.mjs'
const {board,reflex,jobs}=JSON.parse(readFileSync(0,'utf8'))
console.log(JSON.stringify(jobs.map(({mode,train,exam,saved})=>{
  const plane=field(board,reflex,mode,saved)
  if(train){
    for(const [x,q,y] of train)plane.trial(x,q,y)
    return plane.save()
  }
  return exam.map(([x,q])=>plane.trial(x,q))
})))
