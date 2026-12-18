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
    const input=Array(board.sites.length).fill(0)
    if(symbol!==null)input[pins[symbol]]=1
    if(mode==='selected' && board.inhibition){
      const [from,to]=board.inhibition
      if(plane.trace(pins[from])*input[pins[to]]>0)return
    }
    plane.sense(input,{...cut,freeze:frozen})
    previous=symbol
    prediction=plane.forecast(cut)
    return true
  }
  function guess(){
    const scores=pins.map(i=>prediction[i])
    const best=Math.max(...scores)
    return best>0&&scores.indexOf(best)===scores.lastIndexOf(best)?scores.indexOf(best):null
  }
  // Continuous signed projection. No request or phase signal enters here.
  function motor(){
    if(!board.motor)return null
    let drive=0
    for(let i=0;i<board.motor.length;i++)
      drive+=board.motor[i]*plane.trace(pins[i%4],Math.floor(i/4))
    return drive===0?null:Number(drive>0)
  }
  return {arrival,guess,motor,save:()=>({...plane.save(),previous})}
}
