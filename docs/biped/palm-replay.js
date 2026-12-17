const el=s=>document.querySelector(s), c=el('canvas').getContext('2d'), t=el('input'), choice=el('select')
const third = document.body.hasAttribute('data-third')
const liftFrame = third ? 440 : 240
const checkTime = () => third ? times[choice.selectedIndex] : 4.348
let timer, checking=false
window.addEventListener('davinci-redraw', () => draw());
function draw(){
 const [p,gap,loads,extra]=checking ? detail[choice.selectedIndex] : runs[choice.selectedIndex][+t.value]
 el('output').textContent=checking ? checkTime().toFixed(3)+' s' : (t.value/50).toFixed(2)+' s'
 el('#reading').textContent=checking ? 'Lighter knee region: '+Math.min(loads[2],loads[3]).toFixed(1)+'% of body weight' : ''
 c.clearRect(0,0,960,490)
 if(window.Pyro)Pyro.kit(c).ground(960,490,4);else{c.fillStyle='#ead6ab';c.fillRect(0,0,960,490)}
 const xy=([x,y,z])=>[300+660*y,412-660*z]
 const right=third ? (+t.value>=200 && +t.value<400) : (+t.value>=200)!==(choice.selectedIndex===1);const gold='#b4461a', blue='#346e78', pale='#ecd9b3', ink='#3a2210'   // the pyrography board: ember and sea washes, burnt ink
 function line(ids,color,width){
  if (window.DaVinciView?.active) {
   Pyro.kit(c).tube(ids.map(i=>xy(p[i])),width/2,{wash:color})
   return
  }
  c.beginPath()
  ids.forEach(i=>c.lineTo(...xy(p[i])))
  c.lineCap=c.lineJoin='round';c.strokeStyle=ink;c.lineWidth=width+3;c.stroke()
  c.strokeStyle=color;c.lineWidth=width;c.stroke()
 }
 c.fillStyle=ink;c.fillRect(0,412,600,2)
 line([9,7,6,5,0,14,15,16,18],blue,17)
 line([0,1,2,3,4],pale,31)
 line([10,3,19],pale,19)
 line([10,11,12,13],right?gold:blue,15)
 line([19,20,21,22],right?blue:gold,15)
 if (window.DaVinciView?.active) Pyro.kit(c).ball(...xy(p[4]),40)
 else { c.beginPath();c.arc(...xy(p[4]),40,0,2*Math.PI);c.fillStyle=pale;c.fill();c.strokeStyle=ink;c.lineWidth=2.5;c.stroke() }
 function label(str,x,y,color=ink,size=21){
  c.fillStyle=color;c.font='italic '+size+'px Alegreya, Georgia, serif';c.fillText(str,x,y)
 }
 label(right?'Right palm clearance':'Left palm clearance',620,60)
 label(Math.max(0,gap).toFixed(1)+' mm',620,112,gold,42)
 label('Load in % of body weight',620,178)
 loads.forEach((v,i)=>{
  const y=220+52*i
  label(['Right palm','Left palm','Right knee region','Left knee region'][i],620,y)
  label(v.toFixed(1)+'%',865,y)
  c.fillStyle=i===(right?0:1)?gold:blue;c.fillRect(620,y+9,Math.min(320,v*3.2),7)
 })
 if(extra.length)label('Extra floor contact with '+extra.join(', ').replaceAll('_',' '),10,465,gold,18)
}
function stop(){clearInterval(timer);timer=null;el('#play').textContent='Play at half speed'}
el('#play').onclick=()=>{
 if(timer)return stop()
 checking=false
 if(+t.value===+t.max||+t.value===liftFrame)t.value=third ? 380 : 0
 el('#play').textContent='Pause';draw()
 timer=setInterval(()=>{t.value=+t.value+1;draw();if(+t.value===+t.max)stop()},40)
}
function jump(frame,check=false){stop();checking=check;t.value=frame;draw()}
el('#peak').onclick=()=>jump(liftFrame)
el('#first').onclick=()=>jump(third ? 240 : 40)
el('#check').onclick=()=>jump(Math.floor(50*checkTime()),true)
t.oninput=()=>jump(t.value)
choice.onchange=()=>{stop();if(checking)t.value=Math.floor(50*checkTime());draw()}
draw()
document.querySelectorAll('button,select,input').forEach(control=>{control.disabled=false})
