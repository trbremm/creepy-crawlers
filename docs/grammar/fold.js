// Tabulate a pure, named subcomputation. Keep its open expression as provenance.
function fold(shelf, tree, id, make) {
  const built=make(shelf).compile(tree)
  const names=[...new Set(built.nodes.map(n=>n.id).filter(k=>Object.hasOwn(shelf.inputs,k)))]
  const used=shelf.parts.filter(p=>built.nodes.some(n=>n.id===p.id))
  if(used.some(p=>p.states)) throw Error('A single table would forget state')
  const args=names.map(k=>shelf.inputs[k])
  const rows=args.reduce((n,t)=>n*shelf.types[t].length,1)
  if(rows>4096) throw Error('Too many rows to fold')
  const frame=Object.fromEntries(Object.entries(shelf.inputs).map(([k,t])=>[k,shelf.types[t][0]]))
  const table=[]
  function visit(i) {
    if(i===names.length) return table.push(built.step(frame).value)
    for(const v of shelf.types[args[i]]) {
      frame[names[i]]=v
      visit(i+1)
    }
  }
  visit(0)
  const part={id,args,out:shelf.goal,table,origin:{names,tree,parts:used},note:'Frozen expression '+JSON.stringify(tree)}
  const next={...shelf,parts:[...shelf.parts,part]}
  make(next)
  return {shelf:next,tree:[id,...names]}
}
function unfold(part,call) {
  const {names,tree}=part.origin
  function sub(t) {
    if(typeof t==='string') return call[1+names.indexOf(t)]
    const n=t[0]==='*'?3:1
    return [...t.slice(0,n),...t.slice(n).map(sub)]
  }
  return sub(tree)
}
if(typeof module!=='undefined') module.exports={fold,unfold}
