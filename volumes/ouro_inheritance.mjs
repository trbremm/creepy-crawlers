// Supplied bounded shift memory. The two orientations compete for the same
// read face. Each plane carries the sensed displacement of a single inlet.
import {tissue} from './voice.mjs'
import {reflex} from './ouro_reflex.mjs'

export function develop({brain,layers,inlet,contacts,inhibitor,orientation,extra},saved,cut=''){
  const decoder=reflex(brain,saved,cut==='lexical'?'split':'adaptive')
  const mesh=brain.mesh
  const ear=tissue({...mesh,substeps:brain.gene.sample})
  const start=mesh.inputs[0],end=start+mesh.shape[0]*mesh.shape[1]*(mesh.shape[2]-1)
  const width=brain.outcome
  function sense(site) {
    const row=new Float64Array(width)
    row[site]=ear.pulse([start],[1],[end],{split:cut==='ear'})[0]
    return row
  }
  function read(words,query){
    const planes=Array.from({length:layers},()=>new Float64Array(width))
    let depth=0, armed=false, blocked=false, hits=0, answer=0
    for(const word of words){
      const signal=sense(word)
      if(signal[query]>0)hits++
      if(armed){
        if(depth===layers)return null
        // Front insertion shifts the older rows away. Rear insertion
        // leaves the first arrival at the read face.
        if(orientation===1){
          for(let k=depth;k>0;k--)planes[k].set(planes[k-1])
          planes[0].set(signal)
        }else planes[depth].set(signal)
        if(cut==='hold')planes[orientation===1?0:depth].fill(0)
        depth++
      }
      for(const pin of contacts){
        if(signal[pin]<=0 || !depth)continue
        const score=decoder.trial([[pin,1]])
        answer+=planes[0][query]*score
        for(let k=1;k<depth;k++)planes[k-1].set(planes[k])
        planes[--depth].fill(0)
      }
      armed=(signal[inlet]>0 || signal[extra.inlet]>0) && !blocked
      blocked=cut!=='inhibition' && (signal[inhibitor]>0 || signal[extra.veto]>0)
    }
    return hits===1 && answer!==0?Math.sign(answer):null
  }
  return {read,learn:(pin,value)=>decoder.trial([[pin,1]],value),save:decoder.save}
}
