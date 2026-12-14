// The only module that knows how to construct this subject.
import {discover,execute,mirror,original,read} from '../ouroboros/learner.js'
import {compose,changes} from '../ouroboros/alarm.js'

const echo = discover(w=>'0'+w.slice(0,-1)).genome.cells
export const fits = compose(mirror(original).tree,echo,changes).fits
export const cells = fits[0].cells

// Each query is a new cold copy. Access and surgery are independent.
export function instrument(board, access='black', permit=false) {
  return (word,op='watch')=>{
    if(!/^[01]+$/.test(word)) throw Error('binary history required')
    if(op!=='watch' && !(permit && ['sham','zero'].includes(op))) throw Error('no authority')
    const flags=execute(board,word,op==='zero')
    let state=0
    return [...word].map((bit,i)=>{
      const x=+bit, y=+flags[i], env={x,'~s0':state}
      const event={word,t:i+1,x,y,op}
      if(access==='grey'||access==='white') event.m=state
      if(access==='white') event.board=board
      if(read(board.y,env)!==y) throw Error('observer drift')
      state=op==='zero'?0:read(board.s0,env)
      return event
    })
  }
}
export const pair=[{s0:'x',y:'x'},cells]
export const flags=rows=>rows.map(r=>r.y).join('')
export const retry=rows=>flags(rows).indexOf('1',1)+1
