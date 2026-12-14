import {data} from './graft-data.js'
import {read} from '../ouroboros/learner.js'
export const {names,colors,worlds,child}=data
export const probes=[437,4,1]
const digits=q=>[q>>6,q>>4&3,q>>2&3,q&3]
export const prompt=q=>digits(q).map((v,i)=>i?colors[v]:names[v]).join(' ')
export function answer(seed,inner,outer,q){
  const shelf=worlds[seed]
  function emit(k,x,ops){
    if(k!=='E' && k!=='F')return shelf[k][x][ops[0]]
    const [a,b,u,v,dict]=shelf[k]
    const raw=emit(a,x,u.map(i=>ops[i-1]))
    const next=dict[(raw+(k==='E'?inner:outer))%8]
    return emit(b,next,v.map(i=>ops[i-1]))
  }
  const [x,...ops]=digits(q)
  return emit('F',x,ops)
}
export function identify(words){
  const env={}
  child.inputs.forEach((key,i)=>env[key]=words[Math.floor(i/3)]>>(2-i%3)&1)
  return [0,1,2].reduce((v,i)=>v+(read(child.cells['y'+i],env)<<i),0)
}
