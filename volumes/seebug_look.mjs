// One new terminal M-bit readout. No truth, hidden convention or grade here.
import {develop} from './cajal_stop.mjs'
import {recallingBug} from './recalling_bug.mjs'

export function grow(B,board,checkpoint,saved){
  const tissue=develop(board.pupil,saved), g=board.gene
  let body, memory
  function contrast(eye,[a,b],gain){
    return .5+.5*Math.tanh(gain*(eye[a]-eye[b]))
  }
  return {
    reset(){body=recallingBug(B,board.body,checkpoint)},
    open(stream,first,fee,teach,forced,cut){
      memory=body.preview(stream,'M')
      if(![0,1].includes(memory[0])) throw Error('missing M')
      const impression=contrast(first,g.first,g.gains[0])
      tissue.inspect([0,cut==='memory'?0:1+memory[0],cut==='first'?0:1+impression,fee*g.fee_scale])
      const step=tissue.choose(forced===true?[0]:forced===false?[4,5,6]:[0,4,5,6],teach)
      return {memory,impression,action:step.action,loads:step.loads,field:step.field}
    },
    step(eye,a,h){return body.step(eye,a,h,null,null,'live').commands},
    see(head,theta,scene){return body.eyes(head,theta,scene)},
    returnView(eye,fee,teach,cut){
      const value=contrast(eye,g.second,g.gains[1])
      tissue.sense(value,fee,{deaf:cut==='late'})
      const step=tissue.choose([4,5,6],teach)
      return {value,action:step.action,loads:step.loads,field:step.field}
    },
    finish(payment,teach){tissue.finish(payment,teach)},
    save(){return tissue.save()}
  }
}
