'use strict'
const $=id=>document.getElementById(id)
const plate=$('plate'),ctx=plate.getContext('2d'),pen=$('scope').getContext('2d')
let cx,cy,px,py,t,running,historyY,last,drag=false
function reset(){
  cx=px=.13;cy=py=-.09;t=0;running=true;historyY=[];last=performance.now()
  $('view').selectedIndex=$('mode').selectedIndex=0
  $('feedback').checked=$('stack').checked=false
  $('twist').value=9;$('stroke').value=.18;$('play').textContent='Pause'
  draw(0)
}
function draw(dt){
  const twist=+$('twist').value,stroke=+$('stroke').value,mode=$('mode').value
  const fine=$('view').value==='fine',layers=$('stack').checked?8:1
  const sample=field({cx,cy,twist,fine,d:$('view').value==='flat'?0:1.8})
  function value(x,y){
    let s=0
    for(let i=0;i<layers;i++)s+=sample(x,y,t+i/layers,mode,stroke)
    return s/layers
  }
  const speed=()=>.2+($('feedback').checked?value(px,py):0)
  while(dt>0){
    const h=Math.min(dt,1/120)
    t+=h*speed();dt-=h
  }
  const n=layers===8&&!fine?220:420
  if(plate.width!==n)plate.width=plate.height=n
  const im=ctx.createImageData(n,n)
  for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++){
    const a=value((2*i+1)/n-1,(2*j+1)/n-1)
    const w=Math.min(1,Math.abs(a)*(fine?.65:1.5))
    im.data[k++]=246-215*w;im.data[k++]=235-(a>0?199:129)*w
    im.data[k++]=207-(a>0?177:96)*w;im.data[k++]=255
  }
  ctx.putImageData(im,0,0)
  ctx.beginPath();ctx.arc((px+1)*n/2,(py+1)*n/2,n*.014,0,tau)
  ctx.strokeStyle='#fff5da';ctx.lineWidth=4;ctx.stroke()
  ctx.strokeStyle='#bd3817';ctx.lineWidth=2;ctx.stroke()
  historyY.push(value(px,py))
  if(historyY.length>200)historyY.shift()
  pen.clearRect(0,0,400,92);pen.fillStyle='#bba785';pen.fillRect(0,46,400,1)
  pen.beginPath();historyY.forEach((v,i)=>pen.lineTo(400+2*(i-historyY.length),46-40*v))
  pen.strokeStyle='#963919';pen.lineWidth=2;pen.stroke()
  $('meter').textContent='Probe '+value(px,py).toFixed(3)+'  /  '+speed().toFixed(3)+' cyc/s'
  $('phase').textContent=t.toFixed(3)+' TURNS'
  $('angle').textContent=twist+'°';$('amount').textContent=stroke.toFixed(2)
}
function move(e){
  if(!drag)return
  const r=plate.getBoundingClientRect(),x=2*(e.clientX-r.left)/r.width-1,y=2*(e.clientY-r.top)/r.height-1
  if(e.shiftKey){px=x;py=y}else{cx=x;cy=y}
  draw(0)
}
plate.onpointerdown=e=>{drag=true;if(e.isTrusted)plate.setPointerCapture(e.pointerId);move(e)}
plate.onpointermove=move
plate.onpointerup=plate.onpointercancel=()=>drag=false
$('reset').onclick=reset
$('play').onclick=()=>{running=!running;$('play').textContent=running?'Pause':'Play'}
document.querySelectorAll('input,select').forEach(el=>el.oninput=()=>draw(0))
function frame(now){
  if(running)draw(Math.min(.1,(now-last)/1000))
  last=now;requestAnimationFrame(frame)
}
reset()
requestAnimationFrame(frame)
if(location.hash==='#test'){
  const check=ok=>{if(!ok)throw Error('panel assertion')}
  $('play').click();check(!running)
  $('feedback').click();$('stack').click();draw(.1);check(t<-.01&&plate.width===220)
  for(const [id,v] of [['mode','GR'],['mode','overlay'],['view','fine'],['view','flat'],['stroke','.11'],['twist','5']]){
    $(id).value=v;$(id).dispatchEvent(new Event('input'))
    check($(id).value===v||+$(id).value===+v)
  }
  check($('amount').textContent==='0.11'&&$('angle').textContent==='5°')
  for(const shiftKey of [true,false]){
    plate.dispatchEvent(new PointerEvent('pointerdown',{clientX:120,clientY:130,shiftKey}))
    plate.dispatchEvent(new PointerEvent('pointerup'))
  }
  check(cx!==.13&&px===cx)
  $('reset').click();check(t===0&&running&&cx===.13&&!$('stack').checked)
  document.title='PANEL PASS'
}
