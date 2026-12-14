// Only reset-word queries cross the world boundary. No access to the evaluator.
const bits = [0,1]
export const original = (a,b) => Number(a !== b)
export function read(t, env) {
  if (!Array.isArray(t)) return typeof t === 'number' ? t : env[t]
  return read(t[1],env) ? read(t[2],env) : read(t[3],env)
}

// Enumerate distinct behaviours by increasing tree size. No operator names from the target.
export function mirror(ask) {
  const cases = bits.flatMap(a=>bits.map(b=>({a,b})))
  const target = cases.map(({a,b})=>ask(a,b)).join('')
  const known = new Map()
  let tries = 0
  function offer(tree,cost) {
    tries++
    const key = cases.map(env=>read(tree,env)).join('')
    if (!known.has(key)) known.set(key,{tree,cost})
  }
  for (const leaf of [0,1,'a','b']) offer(leaf,0)
  const layers = []
  for (let n=1;n<=3;n++) {
    const pool = [...known.values()]
    layers.push([...known.keys()])
    if (known.has(target)) break
    for (const x of pool) for (const y of pool) for (const z of pool)
      if (x.cost+y.cost+z.cost===n-1) offer(['pick',x.tree,y.tree,z.tree],n)
  }
  if (!known.has(target)) throw Error('search exhausted')
  return {...known.get(target),tries,target,layers}
}

export function port(arm,tree) {
  if (arm==='raw') return original
  return (a,b)=> arm==='cut' || (arm==='lesion' && !a && b) ? 0 : read(tree,{a,b})
}

// Binary class index, cold start class 0. Shannon expansion with equal arms folded.
export function grow(table) {
  const cells = {}
  const width = Math.ceil(Math.log2(table.length))
  const names = Array.from({length:width},(_,i)=>'s'+i)
  function tree(values,depth=0) {
    if (values.every(x=>x===values[0])) return values[0]
    const pin = depth===width ? 'x' : '~'+names[depth]
    const mid = values.length/2
    const a = tree(values.slice(mid),depth+1), b = tree(values.slice(0,mid),depth+1)
    if (JSON.stringify(a)===JSON.stringify(b)) return a
    return a===1 && b===0 ? pin : ['pick',pin,a,b]
  }
  const lines = Array.from({length:2**width},(_,i)=>table[i]??table[0]).flat()
  names.forEach((name,i)=>cells[name]=tree(lines.map(([q])=>q>>(width-i-1)&1)))
  cells.y = tree(lines.map(([,y])=>y))
  return cells
}

export function discover(ask,arm='child',depth=2,part=mirror(original),prefix="") {
  const events=[], samples=new Map(), trace=[]
  const suffixes=['0','1'], reps=[]
  let rows=[], calls=0
  const compare=port(arm,part.tree)
  function emit(kind,note,genome=null) {
    events.push({kind,note,states:reps.length,probes:samples.size,suffixes:[...suffixes],rows,genome})
  }
  emit('Mirror','Four questions gave '+part.target+'. Wires and constants cannot say that.')
  emit('Build','Tried '+part.tries+' expressions. A pair of selectors can decide when two answers differ.',
       {split:part.tree,cells:{}})
  function last(word) {
    if (!samples.has(word)) {
      if (samples.size>=512 || word.length>18) throw Error('probe budget')
      samples.set(word,Number(ask(word).at(-1)))
    }
    return samples.get(word)
  }
  function difference(h,k) {
    for (const s of suffixes) {
      calls++
      if (compare(last(h+s),last(k+s))) return s
    }
  }
  const histories=['']
  for(let i=0;i<depth;i++) for(const h of histories.filter(h=>h.length===i))
    for(const x of bits) histories.push(h+x)
  for(let n=depth+1;n<=prefix.length;n++) histories.push(prefix.slice(0,n))
  // Include successors so an apparent merge can contradict its own next move.
  for(let round=0;round<32;round++) {
    const border=[...new Set([...histories,...histories.flatMap(h=>bits.map(x=>h+x))])]
    rows=border.map(h=>[h,suffixes.map(s=>last(h+s)).join('')])
    reps.length=0
    const find=h=>reps.findIndex(k=>!difference(k,h))
    for(const h of histories) if(find(h)<0) reps.push(h)
    emit('Observe','Reset and ask each ending. Compare the last lamp for each history.')
    let conflict
    outer: for(const h of histories) for(const k of histories) {
      if(h===k || difference(h,k)) continue
      for(const x of bits) {
        const s=difference(h+x,k+x)
        if(s) { conflict={h,k,x,s}; break outer }
      }
    }
    if(conflict) {
      const {h,k,x,s}=conflict
      suffixes.push(x+s)
      trace.push({...conflict,answers:[last(h+x+s),last(k+x+s)]})
      emit('Question',(h||'Start')+' and '+(k||'start')+' looked alike. After '+x+', ending '+s+' separates them. Ask '+x+s+'.')
      continue
    }
    const missing=border.find(h=>find(h)<0)
    if(missing!==undefined) {
      histories.push(missing)
      emit('Extend','Keep history '+missing+' as a new starting point.')
      continue
    }
    const table=reps.map(h=>bits.map(x=>[find(h+x),last(h+x)]))
    const genome={split:part.tree,cells:grow(table)}
    emit('Grow','The table closes on these probes. Try a longer word to challenge it.',genome)
    return {events,genome,table,trace,calls,probes:[...samples],reps}
  }
  throw Error('round budget')
}

export function execute(cells,word,damage=false) {
  let state={}, out=''
  for(const name in cells) state['~'+name]=0
  for(const x of word) {
    const env={...state,x:+x}
    for(const [name,t] of Object.entries(cells)) {
      const value=read(t,env)
      if(name==='y') out+=value
      else state['~'+name]=damage?0:value
    }
  }
  return out
}
