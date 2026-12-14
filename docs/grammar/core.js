// Finite deterministic tree transducers. No evaluation of source text.
function generate(source) {
  const shelf = structuredClone(source)
  const {types, inputs, parts, goal} = shelf
  const check = (ok, why) => { if (!ok) throw Error(why) }
  const name = x => typeof x === 'string' && /^[A-Za-z][A-Za-z0-9_]*$/.test(x)
  const dict = x => x && typeof x === 'object' && !Array.isArray(x)
  check(dict(types) && dict(inputs) && Array.isArray(parts), 'Need types, inputs and parts')
  const known = t => name(t) && Object.hasOwn(types,t)
  for (const [t,d] of Object.entries(types))
    check(name(t) && Array.isArray(d) && d.length && d.every(v=>typeof v==='string') &&
      new Set(d).size===d.length, 'Need distinct string values for '+t)
  check(known(goal),'Unknown goal type')
  const alphabet = new Map(), leaves = Object.entries(inputs)
  for (const [k,t] of leaves) check(name(k) && known(t),'Bad input '+k)
  for (const p of parts) {
    check(p && name(p.id) && !alphabet.has(p.id) && !Object.hasOwn(inputs,p.id),'Invalid or duplicate gene '+p?.id)
    const {id,args,out,states,table} = p
    check(Array.isArray(args) && args.every(known) && known(out),id+' has an unknown port')
    check(states===undefined || (Number.isSafeInteger(states) && states>0), id+' needs positive state count')
    const n = args.reduce((a,t)=>a*types[t].length, states??1)
    check(Array.isArray(table) && table.length===n, id+' needs '+n+' rows')
    table.forEach((v,i)=>{
      if(states) {
        check(Array.isArray(v) && v.length===2 && Number.isInteger(v[1]) && v[1]>=0 && v[1]<states,id+' bad state at '+i)
        v=v[0]
      }
      check(types[out].includes(v),id+' row '+i+' must give '+out)
    })
    alphabet.set(id,p)
  }
  // Least fixed point, keeping a finite witness even for recursive productions.
  const witness = new Map()
  for (const [k,t] of leaves) if(!witness.has(t)) witness.set(t,k)
  for(let size=-1; size!==witness.size;) {
    size=witness.size
    for(const p of parts) if(!witness.has(p.out) && p.args.every(t=>witness.has(t)))
      witness.set(p.out,[p.id,...p.args.map(t=>witness.get(t))])
  }
  const rules = parts.map(({id,args,out})=>({id,args,out,
    joins:args.map(t=>[...leaves.filter(x=>x[1]===t).map(x=>x[0]),...parts.filter(q=>q.out===t).map(q=>q.id)]),
    missing:args.filter(t=>!witness.has(t)), repeat:args[0]===out}))
  const examples = rules.filter(p=>!p.missing.length).map(p=>({
    tree:[p.id,...p.args.map(t=>witness.get(t))],type:p.out}))
  const spec = {version:1,shelf,rules,missing:Object.keys(types).filter(t=>!witness.has(t)),examples}
  const reference = [
    'Write a JSON tree returning '+goal+'. A leaf is a quoted input name. A call is an array starting with the quoted gene name followed by one subtree per ordered argument. No literal values.',
    'For a gene with output equal to its first port, ["*",count,"gene",seed,...remaining arguments] grows 1 to 32 copies, feeding each result into the first port of the next. Each occurrence has private state, initially 0. All run once per tick, children first. Limit 256 expanded nodes.',
    'Domains '+JSON.stringify(types),'Inputs '+JSON.stringify(inputs),
    ...parts.map(p=>p.out+' <- '+p.id+'('+p.args.join(', ')+') '+(p.note||'')+(p.states?' ['+p.states+' states]':'')),
    'Unreachable types '+(spec.missing.join(', ')||'none')
  ].join('\n')

  function compile(tree, target=goal) {
    const nodes=[]
    let budget=256
    function grow(g,t,path) {
      check(--budget>=0,'Growth exceeds 256 nodes')
      if(typeof g==='string') {
        check(Object.hasOwn(inputs,g),path+' missing input '+g)
        check(inputs[g]===t,path+' needs '+t+', got '+inputs[g])
        return nodes.push({id:g,path,type:t,children:[]})-1
      }
      check(Array.isArray(g) && g.length,path+' needs a gene for '+t)
      if(g[0]==='*') {
        const [,n,k,seed,...rest]=g
        check(Number.isInteger(n)&&n>=1&&n<=32&&alphabet.has(k)&&alphabet.get(k).args[0]===t&&alphabet.get(k).out===t,path+' cannot grow '+k)
        let expanded=seed
        for(let i=0;i<n;i++) expanded=[k,expanded,...rest]
        budget++
        return grow(expanded,t,path+'*'+n)
      }
      const [id,...args]=g, p=alphabet.get(id)
      check(p,path+' missing gene '+id+' for '+t)
      check(p.out===t,path+' needs '+t+', got '+p.out)
      check(args.length===p.args.length,path+' '+id+' needs '+p.args.join(', '))
      const children=args.map((a,i)=>grow(a,p.args[i],path+'.'+i))
      return nodes.push({id,path,type:t,children})-1
    }
    const root=grow(tree,target,'root')
    const memory=nodes.map(()=>0)
    function step(frame) {
      const trace=[]
      for(const [k,t] of leaves) check(types[t].includes(frame[k]),'Need '+t+' at '+k)
      nodes.forEach(({id,path,children},i)=>{
        const p=alphabet.get(id)
        let value=frame[id], row=null, before=memory[i]
        if(p) {
          row=children.reduce((r,j,a)=>{
            const d=types[p.args[a]]
            return r*d.length+d.indexOf(trace[j].value)
          },before)
          value=p.table[row]
          if(p.states) [value,memory[i]]=value
        }
        trace.push({id,path,row,value,before,after:memory[i]})
      })
      return {value:trace[root].value,trace}
    }
    return {nodes,step,reset:()=>memory.fill(0)}
  }

  // Trees up to depth d, leaves at depth zero. Count expanded syntax, ignoring repeat aliases.
  function count(d,erase=false) {
    check(Number.isInteger(d)&&d>=0&&d<=5 && parts.every(p=>p.args.length<=8),'Counting limit')
    const base=t=>BigInt(leaves.filter(x=>erase||x[1]===t).length)
    const layer=f=>new Map(Object.keys(types).map(t=>[t,f(t)]))
    let prev=layer(base)
    while(d-->0) prev=layer(t=>parts.filter(p=>erase||p.out===t).reduce(
      (n,p)=>n+p.args.reduce((m,a)=>m*prev.get(a),1n),base(t)))
    return prev.get(goal)
  }
  function edits(tree) {
    compile(tree)
    const result=new Map()
    function visit(g,t,replace) {
      const choices=leaves.filter(x=>x[1]===t).map(x=>x[0])
      for(const p of rules.filter(p=>p.out===t&&!p.missing.length)) {
        choices.push([p.id,...p.args.map(a=>witness.get(a))])
        if(p.repeat) choices.push([p.id,g,...p.args.slice(1).map(a=>witness.get(a))])
        if(Array.isArray(g)&&g[0]!=='*') choices.push([p.id,...g.slice(1)])
      }
      if(Array.isArray(g)&&g[0]!=='*') {
        const a=alphabet.get(g[0]).args
        a.forEach((u,i)=>{
          if(u===t) choices.push(g[i+1])
          for(let j=0;j<i;j++) if(a[j]===u) {
            const c=g.slice()
            ;[c[i+1],c[j+1]]=[c[j+1],c[i+1]]
            choices.push(c)
          }
          visit(g[i+1],u,x=>replace(g.with(i+1,x)))
        })
      }
      for(const x of choices) {
        const c=replace(x)
        try { compile(c) } catch { continue }
        result.set(JSON.stringify(c),c)
      }
    }
    visit(tree,goal,x=>x)
    result.delete(JSON.stringify(tree))
    return [...result.values()]
  }
  return {spec,reference,compile,count,edits,example:witness.get(goal)}
}
if(typeof module!=='undefined') module.exports=generate
