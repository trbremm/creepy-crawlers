// A volume supplies the signed responses. Only outcome residuals teach spatial gain.
// The supplied address aligns a common origin, without a clause or modifier label.
import {reflex} from './ouro_reflex.mjs'

export function field({brain,gene},frozen,mode,saved){
  const reader=reflex(brain,frozen,mode==='split'?'split':'adaptive')
  const widths=mode==='single'?[1]:gene.widths
  const r=gene.radius
  const root=saved?structuredClone(saved.root):widths.map(()=>Array(2*r+1).fill(0))
  const branches=structuredClone(saved?.branches??{})
  function trial(word,q,teacher){
    const hits=[]
    word.forEach((v,i)=>{if(v===q)hits.push(i)})
    if(hits.length!==1 || word.length>r)return null
    if(mode==='old')return reader.trial(word.map(v=>[v,1]))
    const key=word[hits[0]+1]??-1
    let grids=mode==='grow' && Object.hasOwn(branches,key)?branches[key]:root
    const terms=word.map((v,i)=>{
      const x=(i-hits[0])*(mode==='mirror'?-1:1)
      // Nearest lattice centre at each resolution. Odd widths avoid ties.
      const sites=widths.map(w=>r+Math.round(x/w))
      const weight=mode==='near'?1/(1+x*x):
        sites.reduce((sum,k,j)=>sum+grids[j][k],0)/widths.length
      return {sites,weight,signal:reader.trial([[v,1]])}
    })
    const y=terms.reduce((s,t)=>s+t.weight*t.signal,0)
    if(teacher!==undefined){
      const error=teacher-y
      if(mode==='grow' && grids===root && Math.abs(error)>gene.split_error){
        grids=branches[key]=structuredClone(root)
      }
      const energy=terms.reduce((s,t)=>s+t.signal*t.signal,.01)
      for(const {sites,signal} of terms)
        sites.forEach((k,j)=>{grids[j][k]+=gene.rate*error*signal/energy})
    }
    return y
  }
  return {trial,save:()=>structuredClone({root,branches})}
}
