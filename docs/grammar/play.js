'use strict'
const $=id=>document.getElementById(id)
const json=x=>JSON.stringify(x), pretty=x=>JSON.stringify(x,null,2)
const ctx=$('board').getContext('2d')
ctx.scale(2,2)
const P=Pyro.kit(ctx)
let stock,disabled,frame,tree,lang,live,age,editing,index
const tips=[
  'Set x to 0 and y to 1. Then return to x = 1, y = 0. What did hold remember? Clear memory to see the same inputs again.',
  'Hunt leads to seek through the light. Swap the branches, then swap back and try needs = 100. Which link falls quiet?',
  'Change the question while keeping the world still. Try folding the two readers and their comparison into one new part.',
  'X crosses the rails. Grow one more copy at a time. When does the answer return to the input? Edit X to send both inputs to zero and try again.',
  'Unless means the beetle follows the light unless hungry. Stop means it no longer follows. Both arrive while hungry. Discover memory, then try feedBeetle after each. A 1 means pursuit. Every cue advances one tick.'
]
let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(result) {
  repaintDraw = () => draw(result);
  P.ground(720,460,8)
  const label=(s,x,y,size=17,align='center')=>P.label(String(s),x,y,{size,align,bold:true})
  label('Input',32,36,19,'left')
  label('Growth  →',360,36,18)
  label('Answer',688,36,19,'right')
  P.thread([30,51],[690,51],{sag:2})
  if(!result) {
    if (!window.DaVinciView?.redrawing) HyperReceiver.sample(null)
    label('A branch is missing',360,215,30)
    label('Restore its part or grow another tree.',360,250,19)
    return
  }
  const {nodes}=live, root=nodes.length-1, pos=[]
  const depths=nodes.map(()=>0)
  for(const [i,n] of nodes.entries()) if(n.children.length)
    depths[i]=1+Math.max(...n.children.map(k=>depths[k]))
  const leaves=nodes.filter(n=>!n.children.length).length
  let row=0
  nodes.forEach(({children},i)=>{
    const x=root===0?360:78+562*depths[i]/depths[root]
    const y=children.length?children.reduce((v,k)=>v+pos[k][1],0)/children.length:64+(row++ + .5)*374/leaves
    pos.push([x,y])
    for(const k of children) {
      const [u,v]=pos[k], mid=(x+u)/2
      P.thread([u,v],[x,y],{a:.68,sag:10,seed:i+k,w:2})
      P.thread([u,v],[x,y],{a:.52,sag:-6,seed:i+k+9})
      P.knot(mid,(v+y)/2,2.4)
    }
  })
  const r=Math.min(41,143/leaves,210/(depths[root]||1))
  result.trace.forEach(({id,value},i)=>{
    const [x,y]=pos[i],size=Math.min(r,i===root?41:32)
    P.ball(x,y,size,{seed:i+7,ry:size*.76,wash:Pyro.tint(i===root?'ember':'ash',i===root ? .28 : .12)})
    if(r>10) {
      label(id.slice(0,12),x,y-size*.8-6,Math.min(17,r*.55))
      label(value.slice(0,9),x,y+6,Math.min(value.length>4?13:21,r*.68))
    }
  })
}
function step() {
  if(!live) return
  const result=live.step(frame)
  HyperReceiver.sample(()=>result.trace.map(t=>t.before===t.after?-1:1));
  const last=result.trace.at(-1)
  const part=stock.parts.find(p=>p.id===last.id)
  $('state').textContent=part?.states?'State '+last.after+' of 0–'+(part.states-1):''
  $('tick').textContent='Tick '+(++age)+' · '+result.value
  $('trace').textContent=result.trace.map(t=>t.path+'  '+t.id+' → '+t.value+
    (t.row===null?'':'   row '+t.row+'   state '+t.before+' → '+t.after)).join('\n')
  draw(result)
}
function grow(next) {
  tree=next
  $('state').textContent=$('finding').textContent=''
  $('audit').hidden=true
  $('copies').hidden=tree?.[0]!=='*'
  if(!$('copies').hidden) {
    $('depth').value=tree[1]
    $('number').textContent=tree[1]
  }
  $('genome').value=json(tree)??'null'
  $('diagnostic').textContent=$('tick').textContent=$('trace').textContent=''
  $('mutations').replaceChildren()
  age=0
  try {
    live=lang.compile(tree)
    const changes=lang.edits(tree)
    $('mutations').add(new Option(changes.length+' valid edits',''))
    changes.forEach(c=>$('mutations').add(new Option(json(c),json(c))))
    step()
  } catch(e) {
    live=null
    draw(null)
    $('diagnostic').textContent=e.message
  }
}
function edit(i) {
  editing=i
  const t=stock.goal
  $('part').value=pretty(stock.parts[i]??{id:'copy'+stock.parts.length,args:[t],out:t,table:stock.types[t]})
  $('editor').open=true
}
// Enumerate only small populations. Skip productions with an empty child pool.
function browse(total) {
  $('browse').style.display=total>0n && total<=250n?'flex':'none'
  $('trees').replaceChildren(new Option('Choose a genome',''))
  if(total===0n || total>250n) return
  const {shelf,rules}=lang.spec
  const leaves=t=>Object.keys(shelf.inputs).filter(k=>shelf.inputs[k]===t)
  function pool(t,d) {
    const result=leaves(t)
    if(d) for(const p of rules.filter(p=>p.out===t && !p.missing.length)) {
      if(d===1 && p.args.some(a=>!leaves(a).length)) continue
      if(d===2 && p.args.some(a=>!leaves(a).length && !rules.some(q=>q.out===a && q.args.every(b=>leaves(b).length)))) continue
      let products=[[p.id]]
      for(const a of p.args) {
        const options=pool(a,d-1)
        products=products.flatMap(prefix=>options.map(x=>[...prefix,x]))
      }
      result.push(...products)
    }
    return result
  }
  for(const g of pool(shelf.goal,2)) $('trees').add(new Option(json(g),json(g)))
}
$('trees').onchange=e=>{
  if(e.target.value) grow(JSON.parse(e.target.value))
  e.target.selectedIndex=0
}
$('depth').oninput=e=>grow(tree.with(1,Number(e.target.value)))
function refresh(next) {
  const shelf={...stock,parts:stock.parts.filter(p=>!disabled.has(p.id))}
  lang=generate(shelf)
  $('raw').value=pretty(shelf)
  $('domains').textContent=pretty(stock.types)
  $('guide').textContent=lang.reference
  $('grammar').textContent=['Goal  '+stock.goal,...lang.spec.rules.map(p=>p.out+' ← '+p.id+'('+p.args.join(', ')+')'+
    (p.missing.length?' · needs '+p.missing.join(', '):p.repeat?' · can repeat':''))].join('\n')
  try {
    const total=lang.count(2)
    $('count').textContent=total.toLocaleString()+' possible trees'
    browse(total)
  } catch { $('count').textContent='Too many ports to count';browse(0n) }
  $('parts').replaceChildren()
  stock.parts.forEach((p,i)=>{
    const row=document.createElement('div'), toggle=document.createElement('input')
    row.className='part'
    toggle.type='checkbox'
    toggle.checked=!disabled.has(p.id)
    toggle.setAttribute('aria-label',p.id)
    toggle.onchange=()=>{
      if(toggle.checked) disabled.delete(p.id)
      else disabled.add(p.id)
      refresh(tree)
    }
    const label=document.createElement('span'), button=document.createElement('button')
    label.textContent=p.id+' → '+p.out
    label.title=p.note||''
    button.textContent='Edit'
    button.onclick=()=>edit(i)
    row.append(toggle,label,button)
    $('parts').append(row)
  })
  $('signals').replaceChildren()
  for(const [k,t] of Object.entries(stock.inputs)) {
    const label=document.createElement('label'), select=document.createElement('select')
    label.textContent=k
    select.setAttribute("aria-label",k)
    for(const v of stock.types[t]) select.add(new Option(v,v))
    select.value=frame[k]
    select.onchange=()=>{frame[k]=select.value;step()}
    label.append(select)
    $('signals').append(label)
  }
  $('error').textContent=''
  $('editor').open=false
  grow(next)
}
function loadSample(i) {
  index=i
  const sample=structuredClone(samples[i]??silenceSample)
  $('lag').hidden=i!==samples.length
  stock=sample.shelf
  frame=sample.frame
  disabled=new Set()
  $('hint').textContent=tips[i]
  Array.from($('tabs').children).forEach((el,j)=>el.setAttribute('aria-pressed',j===i))
  refresh(sample.tree)
}
function action(id,fn) {
  $(id).onclick=()=>{
    $('error').textContent=''
    try { fn() } catch(e) { $('error').textContent=e.message; $('diagnostic').textContent=e.message }
  }
}
Array.from($('tabs').children).forEach((el,i)=>el.onclick=()=>loadSample(i))
action('step',step)
action('reset',()=>grow(tree))
action('grow',()=>grow(JSON.parse($('genome').value)))
action('witness',()=>grow(lang.example))
action('swap',()=>{
  if(!Array.isArray(tree)||tree.length<3||tree[0]==='*') throw Error('Choose a root with two inputs')
  grow([tree[0],tree[2],tree[1],...tree.slice(3)])
})
$('mutations').onchange=e=>{if(e.target.value) grow(JSON.parse(e.target.value))}
action('new',()=>edit(stock.parts.length))
action('restore',()=>loadSample(index))
action('save',()=>{
  const candidate=structuredClone(stock)
  const p=JSON.parse($('part').value)
  candidate.parts[editing]=p
  generate(candidate)
  disabled.delete(stock.parts[editing]?.id)
  stock=candidate
  refresh(tree)
})
action('import',()=>{
  const next=JSON.parse($('raw').value), generated=generate(next)
  stock=next
  $('lag').hidden=true
  disabled=new Set()
  frame=Object.fromEntries(Object.entries(stock.inputs).map(([k,t])=>[k,stock.types[t][0]]))
  $('hint').textContent='Changing an input advances one tick.'
  refresh(generated.example)
})
action('fold',()=>{
  const folded=fold(lang.spec.shelf,tree,'bud'+stock.parts.length,generate)
  const next={...stock,parts:[...stock.parts,folded.shelf.parts.at(-1)]}
  generate(next)
  stock=next
  refresh(folded.tree)
})
action('lag',()=>grow(['lag',tree]))
action('discover',()=>{
  const result=discoverFold(lang.spec.shelf,tree,'learned'+stock.parts.length,generate)
  const a=result.audit
  const events=word=>word.map(i=>Object.values(a.frames[i]).join('/')).join(' → ')||'reset'
  if(!result.shelf) throw Error('Fold rejected after '+events(a.proof.counterexample))
  const next={...stock,parts:[...stock.parts,result.shelf.parts.at(-1)]}
  generate(next)
  stock=next
  refresh(result.tree)
  const retries=a.firstAttempt
  $('finding').textContent=a.states+' memory states · '+(a.queries+(retries?.queries||0))+
    ' replays · '+a.proof.transitions+' verified transitions.'
  $('audit').hidden=false
  $('witnesses').textContent=[
    ...(retries?['First model failed on '+events(retries.proof.counterexample)+'. Retested its prefixes.']:[]),
    ...a.splits.map(s=>events(s.a)+' vs '+events(s.b)+'\nTry '+events(s.probe)+' → '+s.left+' vs '+s.right),
    ...a.representatives.map((h,i)=>'State '+i+' reached by '+events(h))
  ].join('\n\n')
})
action('open',()=>{
  const p=stock.parts.find(p=>p.id===tree?.[0])
  if(!p?.origin) throw Error('Choose a folded root')
  grow(unfold(p,tree))
})
action('download',()=>{
  const url=URL.createObjectURL(new Blob([pretty({...lang.spec,reference:lang.reference,tree})],{type:'application/json'}))
  const a=document.createElement('a')
  a.href=url
  a.download='language.json'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(url),2000)
})
loadSample(location.hash==='#silence'?samples.length:1)

