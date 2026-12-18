import net from "node:net"
import {createInterface} from "node:readline"
import {selective} from "../volumes/selective.mjs"
let attempts=0
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error("offline")}
const lines=createInterface({input:process.stdin,crlfDelay:Infinity})
const send=data=>console.log(JSON.stringify(data))
let brain,board
for await(const line of lines){
  const q=JSON.parse(line)
  if(q.board){
    board=q.board
    brain=selective(board,q.state)
    send("ready")
  }else if(q.arena){
    const {run}=await import("./bug_arena.mjs")
    brain.reset()
    send(run(board,brain.save(),q.arena))
  }else if(q.practice){
    brain.reset()
    q.practice.forEach(brain.observe)
    send(brain.attempt(q.cue))
  }else if(Object.hasOwn(q,"bit")){
    send(brain.outcome(q.bit,q.probe)??"ok")
  }else if(q.save){
    brain.reset()
    send(brain.save())
  }else if(q.exam){
    send(q.exam.map(({stream,cues})=>{
      brain.reset()
      stream.forEach(brain.observe)
      return cues.map(c=>brain.associate(c))
    }))
  }else throw Error("unknown packet")
  if(attempts)throw Error("network attempt")
}
