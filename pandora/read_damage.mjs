// Count exact address collisions outside the pupil after each old probe.
import net from "node:net"
import {readFileSync} from "node:fs"
import {develop} from "../volumes/return_seams.mjs"
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("offline")}
const {board,links,streams}=JSON.parse(readFileSync(0,"utf8"))
const b=develop(board,{...develop(board).save(),links})
const keys=Array.from({length:4},()=>new Map())
const result=streams.map(stream=>{
  b.reset()
  stream.forEach(s=>b.observe(s))
  return keys.map((seen,i)=>{
    if(i)b.recall()
    const {x,v,load}=b.save().field
    if(x.some(Boolean)||v.some(Boolean))throw Error("residual wave")
    const key=JSON.stringify(load)
    if(!seen.has(key))seen.set(key,seen.size)
    return seen.get(key)
  })
})
console.log(JSON.stringify(result))
