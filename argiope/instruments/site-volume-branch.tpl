<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui}
main{width:min(1100px,93%);margin:2em auto}h1,h2{font: bold 2.6em/1.05 Georgia;margin:.4em 0}h2{font-size:1.45em}
section{display:grid;grid-template-columns:1.65fr 1fr;gap:4%;align-items:start}
figure{margin:0;position:sticky;top:12px}canvas{width:100%;display:block;border:1px solid var(--line);border-radius:16px}
figcaption{padding:10px;text-align:center;font:italic 1.25em Georgia}
input{width:9em} #bits div{display:flex;align-items:center;gap:6px} #bits span{width:5em} button,input{font:inherit;background:var(--panel);color:inherit;border:1px solid var(--dim);border-radius:8px;padding:8px;margin:4px 2px;cursor:pointer}
button[aria-pressed=true]{background:var(--acc);color:var(--panel)}small{color:var(--dim)}
aside,figure{min-width:0}
textarea,#tapes{display:block;width:100%;font:16px/1.5 monospace;padding:10px;border:1px solid var(--line);border-radius:8px;color:var(--ink);background:var(--panel);white-space:pre;overflow:auto}
#tapes{margin:8px 0;white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:760px){section{display:block}figure{position:relative;top:0}h1{font-size:2em}}
</style><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main><h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<section><figure><canvas width="1200" height="800" aria-label="Dialogue tree with the chosen path in heavy ink"></canvas>
<figcaption aria-live="polite"></figcaption></figure>
<aside><h2>@@AG:fields:h2@@</h2>
<div data-material="Scanner and reader">Move a line, then ask again.</div>
<small>Each hidden bank has a ring of points in channel order. Both questions use the same material. Clear dents before the next question to remove its history.</small>
<p>@@AG:fields:p-2@@</p>
<div id="bits"></div>
<button id="move">@@AG:fields:button@@</button>
<p>@@AG:fields:p-3@@</p>
<p id="verdict" aria-live="polite"></p>
<small>Use three distinct names of up to 12 letters, digits or underscores. Each question goes through the byte scanner below.</small>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@ <code>print1</code> inside the brackets to <code>print</code>. Add spaces before the equals signs. Watch where each digit lands.</p>
<label for="prompt">@@AG:fields:label@@</label>
<textarea id="prompt" rows="5" spellcheck="false" maxlength="512" wrap="off">&gt;&gt;&gt; print1 = 0
&gt;&gt;&gt; print  = 1
&gt;&gt;&gt; print0 = 0
&gt;&gt;&gt; print(print1)</textarea>
<output id="tapes" aria-live="polite"></output>
<button id="reset">@@AG:fields:button-2@@</button>
<p><small>The scanner writes four names and three bits. Each name has 32 slots. Use three distinct ASCII names and a query in the form shown. The scanner can misread other formats. Text is never executed.</small></p>
</aside></section></main>
<script src="../style/pyro.js"></script><script src="branch.js"></script><script src="reader.js"></script><script src="raw.js"></script>
<script>
const previous = new WeakMap()
function begin(model){
  const h=previous.get(model) || new Float64Array(model.bias.length)
  const drive=HyperBench.radial(model,h)
  h.fill(0)
  previous.set(model,h)
  return {drive,h}
}
function bit(r,a,b,model=branch){
  const x=[r,a,b].map(v=>2*v-1)
  const bank=begin(model)
  let score=0
  for(const cell of model.weights){
    model.read.forEach((v,j)=>{
      const drive=x.reduce((s,n,i)=>s+n*cell[i][j],model.bias[j])
      const activation=Math.tanh(drive+.1*bank.drive[j])/model.weights.length
      bank.h[j]+=activation
      score+=v*activation
    })
  }
  return Number(score>0)
}
function route(r,left,right){
  return left.map((a,i)=>[0,1,2].reduce((s,k)=>s+(bit(r,(a>>k)&1,(right[i]>>k)&1)<<k),0))
}
const $=s=>document.querySelector(s), ctx=$('canvas').getContext('2d'), pen=Pyro.kit(ctx)
const bits=[0,0,1], names=['bell','horn','drum'], order=[0,1,2]
const rows=names.map((name,i)=>{
  const row=document.createElement('div'), label=document.createElement('span')
  label.textContent=['Index','Left','Right'][i]
  const field=document.createElement('input'), button=document.createElement('button')
  field.value=name
  field.maxLength=12
  field.setAttribute('aria-label',label.textContent+' name')
  field.oninput=()=>{names[i]=field.value;draw()}
  button.onclick=()=>{bits[i]^=1;draw()}
  row.append(label,field,button)
  $('#bits').append(row)
  return {row,button}
})
$('#move').onclick=()=>{
  const i=order.shift()
  order.push(i)
  $('#bits').append(rows[i].row)
  draw()
}
function pulse(state,byte){
  const bank=begin(rawModel)
  const x=Array.from({length:15},(_,i)=>i<7?2*((byte>>i)&1)-1:Number(i===7+state))
  const z=new Float64Array(19)
  for(const w of rawModel.weights){
    for(let j=0;j<rawModel.bias.length;j++){
      let a=rawModel.bias[j]
      for(let k=0;k<x.length;k++)a+=x[k]*w[k][j]
      const h=Math.tanh(a+.1*bank.drive[j])/rawModel.weights.length
      bank.h[j]+=h
      for(let k=0;k<z.length;k++)z[k]+=h*rawModel.read[j][k]
    }
  }
  const best=a=>a.indexOf(Math.max(...a))
  const out=[best(z.slice(0,8)),best(z.slice(8))]
  return out
}
function ask(text){
  const tapes=['','','',''], values=[-1,-1,-1]
  let phase=0
  for(const ch of text){
    const byte=ch.codePointAt(0)
    if(byte>127)throw new Error('Use ASCII characters.')
    const [next,cmd]=pulse(phase,byte)
    phase=next
    if(cmd>=1 && cmd<=4){
      tapes[cmd-1]+=ch
      if(tapes[cmd-1].length>reader.width)throw new Error('A name exceeded 32 bytes.')
    }else if(cmd>=5)values[(cmd-5)>>1]=(cmd-5)&1
  }
  const query=tapes[3],lines=values.map((v,i)=>[tapes[i],v])
  let answer=0
  const hits=[]
  for(const [key,value] of lines){
    let state=1
    for(let i=0;i<reader.width;i++){
      const a=key.charCodeAt(i)|0, b=query.charCodeAt(i)|0
      for(let k=7;k>=0;k--)state=bit(state,(a>>k)&1,(b>>k)&1,reader)
    }
    hits.push(state)
    answer=bit(state,answer,value)
  }
  return {answer,line:hits.indexOf(1)+1,lines,query,
    usable:!values.includes(-1)&&!tapes.includes('')&&hits.reduce((a,b)=>a+b,0)===1}
}
function single(){
  const out=$('#tapes')
  try{
    const r=ask($('#prompt').value)
    out.textContent=r.lines.map(([n,v],i)=>(i+1)+'   '+n+'  →  '+(v<0?'?':v)).join('\n')+
      '\nAsk '+r.query+'  →  '+(r.usable?r.answer:'?')
  }catch(e){out.textContent=e.message}
}
$('#prompt').oninput=single
$('#reset').onclick=()=>{$('#prompt').value=$('#prompt').defaultValue;single()}
single()
const actions=['close','open']
function draw(){
  rows.forEach(({button},i)=>{
    button.textContent='= '+bits[i]
    button.setAttribute('aria-label','Flip '+names[i])
    button.setAttribute('aria-pressed',String(!!bits[i]))
  })
  pen.ground(1200,800)
  if(new Set(names).size!==3 || names.some(n=>!/^[A-Za-z0-9_]{1,12}$/.test(n))){
    $('figcaption').textContent='Enter three different names.'
    $('#verdict').textContent=''
    return
  }
  const text=order.map(i=>'>>> '+names[i]+' = '+bits[i]+'\n').join('')
  const first=ask(text+'>>> print('+names[0]+')\n')
  const [codon,a,b]=route(first.answer,[3,0,1],[4,0,1])
  const q=codon-2, second=ask(text+'>>> print('+names[q]+')\n')
  const [action]=route(second.answer,[a],[b])
  ctx.save()
  ctx.scale(2,2)
  function label(s,x,y,strong){
    pen.label(s,x,y,{align:'center',size:Math.min(strong?27:23,Math.floor(410/s.length)),bold:strong,a:strong?1:.6})
  }
  function link(start,end,on){
    if(on)pen.tube([start,[(start[0]+end[0])/2,start[1]+35],end],4)
    else pen.thread(start,end)
    pen.ball(...end,on?11:6)
  }
  label(names[0]+' → '+first.answer,300,48,true)
  for(const i of [1,2]){
    const x=i===1?150:450
    link([300,80],[x,165],q===i)
    label(names[i]+(q===i?' → '+second.answer:''),x,208,q===i)
    for(const j of [0,1]){
      const leaf=x-67+134*j, on=q===i&&action===j
      link([x,232],[leaf,314],on)
      label(actions[j],leaf,361,on)
    }
  }
  pen.ball(300,80,13)
  ctx.restore()
  $('figcaption').textContent=names[0]+' gave '+first.answer+', '+names[q]+' gave '+second.answer+' → '+actions[action]
  $('#verdict').textContent='The reader found '+names[0]+' on line '+first.line+' and '+names[q]+' on line '+second.line+'.'
}
draw()
</script><script src="../style/pin.js" data-pin="figure"></script></body></html>
