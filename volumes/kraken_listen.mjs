// The gate has no access to the cue identity, task or clock.
import {develop} from './cajal_stop.mjs'
export function listener(board,saved){
  const tissue=develop(board,saved)
  return {
    ask(lobes,price,teach){
      const signal=Math.tanh(lobes[1].channel.drive/8)
      tissue.inspect([0,0,1+signal,5*price])
      const {action,loads}=tissue.choose([4,5],teach)
      return {ask:action===5,signal,loads:loads.slice(4,6)}
    },
    finish:(payment,teach)=>tissue.finish(payment,teach),
    save:()=>tissue.save()
  }
}
