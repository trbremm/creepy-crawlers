// Offline isolated word volumes. No spelling, role, target or query type at prediction.
import {tissue} from './voice.mjs'
import {predictionSheet} from './ouro_temporal.mjs'

export function reflex({sheet,mesh,gene:g,outcome:n}, saved, mode='adaptive') {
  const ears = Array.from({length:n},()=>tissue({...mesh,substeps:g.sample}))
  const gain = saved?.gain.slice() ?? Array(n).fill(1)
  const decay = saved?.decay.slice() ?? Array(n).fill(g.decay)
  if (mode==='unit') gain.fill(1)
  if (mode==='flat') decay.fill(g.decay)
  const plane = predictionSheet(sheet,saved?.plane)
  const zero = () => Array(n+1).fill(0)
  const inlet = mesh.inputs[0], outlet = inlet + mesh.shape[0]*mesh.shape[1]*(mesh.shape[2]-1)
  // First substep converts velocity to displacement, then six axial transfers.
  const scale = mesh.damping*mesh.axial**6
  function trial(tokens, reveal) {
    const frozen = reveal===undefined
    const trace=zero(), derivative=zero()
    for (const [site,strength] of tokens) {
      for(let j=0;j<n;j++){
        derivative[j]=decay[j]*derivative[j]+trace[j]
        trace[j]*=decay[j]
      }
      const cut={split:mode==='split'}
      const ear=ears[site]
      trace[site]+=ear.pulse([inlet],[strength*gain[site]],[outlet],cut)[0]/scale
    }
    // A blank frame after each reveal leaves no predecessor for the new phrase.
    plane.forecast()
    plane.sense(trace,{freeze:true})
    const prediction=plane.forecast()[n]
    if(!frozen) {
      const prior=plane.save().cells[n].active
      const feedback=zero()
      feedback[n]=reveal
      const error=plane.sense(feedback).residual[n]
      // Return the local residual along the old, transmitting contact only.
      for(const {id,w} of prior) {
        const site = id===0 ? n : id-1 // own site first, then ascending neighbours
        if(site===n || trace[site]===0) continue
        const credit=error*w
        if(mode!=='fixed') gain[site]=Math.min(g.maximum,Math.max(.25,
          gain[site]+g.rate*credit*trace[site]/gain[site]+g.relaxation*(1-gain[site])))
        if(mode!=='fixed' && mode!=='gain') decay[site]=Math.min(1,Math.max(.5,
          decay[site]+g.persistence*credit*derivative[site]+g.relaxation*(g.decay-decay[site])))
      }
    }
    plane.forecast()
    plane.sense(zero(),{freeze:true})
    return prediction
  }
  function save() {
    const cold=predictionSheet(sheet).save()
    cold.cells[n].active=plane.save().cells[n].active
    return {gain,decay,plane:cold}
  }
  return {trial,save}
}
