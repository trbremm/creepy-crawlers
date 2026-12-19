import {readFileSync} from 'node:fs'
import {develop} from '../volumes/ouro_inheritance.mjs'

const {board,lessons,saved,probes,cuts}=JSON.parse(readFileSync(0,'utf8'))
if(lessons){
  const child=develop(board)
  for(const [pin,value] of lessons) child.learn(pin,value)
  console.log(JSON.stringify({state:child.save(),answers:probes.map(([x,q])=>child.read(x,q))}))
}else{
  const outputs={}
  for(const cut of cuts){
    const child=develop(board,cut==='birth'?undefined:saved,cut)
    outputs[cut]=probes.map(([x,q])=>child.read(x,q))
  }
  console.log(JSON.stringify(outputs))
}
