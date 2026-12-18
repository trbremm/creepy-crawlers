import net from "node:net"
import {createInterface} from "node:readline"
import {selective} from "../volumes/selective.mjs"
let attempts=0
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error("offline")}
const lines=createInterface({input:process.stdin,crlfDelay:Infinity})
const send=data=>console.log(JSON.stringify(data))
let brain,board,twins,bin,returns,sustain,trial=0
for await(const line of lines){
  const q=JSON.parse(line)
  if(q.board){
    board=q.board
    brain=selective(board,q.state)
    send("ready")
  }else if(q.rehearse){
    if(!board.gene.regulation_school?.school||twins)throw Error("not in school")
    sustain=q.sustain===true
    const state=brain.save()
    state.randomState=(state.randomState+Math.imul(++trial,2654435761))>>>0
    twins=[selective(board,state),selective(board,state)]
    returns=[[],[]]
    bin=null
    send("ready")
  }else if(q.pair){
    send(twins.map(t=>{
      t.reset()
      q.pair.forEach(t.observe)
      return t.attempt(q.cue)
    }))
  }else if(q.bits){
    const {span,horizon}=board.gene.regulation_school
    const n=returns[0].length
    const events=twins.map((t,i)=>t.outcome(q.bits[i],i===1&&(n===span-1||(sustain&&n>=span))))
    if(n<span && q.bits[0]!==q.bits[1])throw Error("unmatched prefix")
    if(n===span-1)bin=events[0].condition??events[0].bin
    returns.forEach((a,i)=>a.push(q.bits[i]))
    if(n+1===span+horizon){
      brain.consolidate(bin,returns.map(a=>a.slice(span)))
      twins=undefined
    }
    send("ok")
  }else if(q.survey){
    const state=brain.save()
    send(q.survey.map(({stream,cue},i)=>{
      const copy=selective(board,{...state,randomState:(state.randomState+Math.imul(i+1,2654435761))>>>0})
      stream.forEach(copy.observe)
      return {reply:copy.attempt(cue),lost:copy.inspectCue(cue)}
    }))
  }else if(q.arena){
    const {run}=await import("./bug_arena.mjs")
    brain.reset()
    send(run(board,brain.save(),q.arena))
  }else if(q.practice){
    brain.reset()
    q.practice.forEach(brain.observe)
    send(brain.attempt(q.cue))
  }else if(Object.hasOwn(q,"bit")){
    send(brain.outcome(q.bit,q.probe,q.confirm)??"ok")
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
