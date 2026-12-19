// The only new path into Seebug is a signed connection to the steer cord.
import {selective} from "./selective.mjs"

function carry(object,fields,old){
  const state={}
  for(const key of fields.split(" ")){
    const value=object[key]
    if(old){
      if(ArrayBuffer.isView(value))value.set(old[key])
      else object[key]=structuredClone(old[key])
    }
    state[key]=ArrayBuffer.isView(object[key])?Array.from(object[key]):structuredClone(object[key])
  }
  return state
}

export function recallingBug(B,board,checkpoint,old){
  const {kind,segments,gain}=board.gene.insect
  const bodyBrain=new B.Brain(kind,segments)
  const memory=selective(board,checkpoint)
  function tissueState(saved){
    const b=bodyBrain
    if(saved)b.hl.forEach((v,i)=>v.set(saved.legs[i]))
    return {core:carry(b,"s_prev c_prev t",saved?.core),
      clock:carry(b.clock,"h prev t",saved?.clock),
      wave:carry(b.wave,"h prev",saved?.wave),
      eyes:carry(b.seer,"he hm hs m o",saved?.eyes),
      cord:carry(b.cord,"h prev",saved?.cord),
      legs:b.hl.map(v=>Array.from(v))}
  }
  if(old)tissueState(old)
  function step(eye,a,h,contact,cue,arm){
    if(contact!==null)memory.observe(contact)
    const reply=cue && arm!=="memoryCut"?memory.associate(cue,{cut:arm==="outputCut"}):[null,null,null]
    const signal=reply[2]===null?0:gain*(1-2*reply[2])
    const join=arm==="cross"?-signal:signal
    const commands=bodyBrain.step(eye,a,h,join)
    return {commands,reply,join,steer:bodyBrain.s_prev[0],cord:bodyBrain.sseg[0]}
  }
  function preview(stream,cue){
    memory.reset()
    stream.forEach(memory.observe)
    return memory.associate(cue)
  }
  return {step,preview,eyes:(...args)=>bodyBrain.eyes(...args),
          save:()=>({brain:tissueState(),memory:memory.save()})}
}
