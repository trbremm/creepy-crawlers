import net from "node:net"
import {readFileSync} from "node:fs"
import {develop} from "../volumes/return_seams.mjs"

let attempts=0
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error("offline")}
const {board,saved,episodes,mode,price,cut}=JSON.parse(readFileSync(0,'utf8'))
const brain=develop(board,saved)
const results=[],changes=[]
for(const {reset,observations,count,labels,delay=0,hold=false} of episodes){
  if(!Number.isSafeInteger(count)||count<0||count>1000||
     (labels&&labels.length!==count))throw Error("bad return count")
  if(reset)brain.reset()
  for(const s of observations)brain.observe(s)
  if(!Number.isInteger(delay)||delay<0||delay>1000)throw Error("bad delay")
  for(let i=0;i<delay;i++)brain.wait()
  const replies=[]
  for(let i=0;i<count;i++){
    replies.push(brain.recall(cut,hold))
    if(labels){
      const update=brain.feedback(labels[i],{mode,price})
      if(update)changes.push(update)
    }
  }
  results.push(replies)
}
if(attempts)throw Error("network attempt")
const change=changes.at(-1)??null
console.log(JSON.stringify({results,change,changes,saved:brain.save()}))
