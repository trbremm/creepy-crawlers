// Isolated examiner. Encode and recall run in separate processes.
// The only per-case payload allowed into recall is a conductance vector.
import net from "node:net"
import {readFileSync} from "node:fs"
import {develop} from "../volumes/return_seams.mjs"
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("offline")}
const {board,op,items,links}=JSON.parse(readFileSync(0,'utf8'))
function quiet(b,n){
  if(!Number.isInteger(n)||n<0||n>1000)throw Error("bad gap")
  for(let i=0;i<n;i++)b.wait()
}
function isolate(b){
  const {x,v,load}=b.save().field
  if(x.some(Boolean)||v.some(Boolean)||Math.abs(load.reduce((a,x)=>a+x,0)-27)>1e-8)
    throw Error("nonisolated seam")
  return load
}
const blank=develop(board).save()
const result=items.map(e=>{
  if(op==="encode"){
    const b=develop(board)
    e.symbols.forEach((s,i)=>{quiet(b,e.gaps[i]);b.observe(s);isolate(b)})
    return isolate(b)
  }
  if(op!=="read")throw Error("bad operation")
  const b=develop(board,{...blank,links,field:{...blank.field,load:e.load}})
  isolate(b)
  return e.gaps.map(n=>{
    quiet(b,n)
    const answer=b.recall(false,e.hold)
    isolate(b)
    return answer
  })
})
console.log(JSON.stringify(result))
