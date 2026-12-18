// A supplied coincidence gate advances temporal traces on a locally detected
// arrival. No elapsed time, question, target identity or phase enters the sheet.
import {predictionSheet} from './ouro_temporal.mjs'
export function events(board,mode,saved){
  const plane=predictionSheet(board,saved,mode==='blank'?'zero':'local')
  const pins=[6,7,11,12]
  const cut={freeze:mode==='frozen',disconnect:mode==='cut'}
  let previous=saved?.previous??null
  let prediction=plane.forecast(cut)
  function arrival(symbol,frozen=false){
    if(symbol===null&&mode!=='ticks')return
    if(mode==='change'&&symbol===previous)return
    previous=symbol
    const input=Array(board.sites.length).fill(0)
    if(symbol!==null)input[pins[symbol]]=1
    plane.sense(input,{...cut,freeze:frozen})
    prediction=plane.forecast(cut)
  }
  function guess(){
    const scores=pins.map(i=>prediction[i])
    const best=Math.max(...scores)
    return best>0&&scores.indexOf(best)===scores.lastIndexOf(best)?scores.indexOf(best):null
  }
  return {arrival,guess,save:()=>({...plane.save(),previous})}
}
