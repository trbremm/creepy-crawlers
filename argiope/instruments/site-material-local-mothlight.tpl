<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1,viewport-fit=cover">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;color:#422a19;background:#f6efdb;font:16px/1.45 system-ui}main{width:min(1020px,94%);margin:0 auto 4rem}header,.bar,.row,.tools{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{margin:15px 0 10px}a{color:inherit}small,.cc-home,.label{font:bold 12px/1.3 system-ui;letter-spacing:.13em;text-transform:uppercase}h1{font:normal clamp(38px,6vw,66px)/1 Georgia;margin:0;letter-spacing:-.05em}.brand{display:flex;align-items:center;gap:14px}.brand svg{width:63px;height:53px}.bar{padding:10px 0}.scores{display:flex;align-items:center;gap:15px}.scores b{font:700 33px Georgia;min-width:24px;text-align:center}.bar span{font-size:14px}.rust{color:#903e20}.teal{color:#24605c}
canvas{display:block;width:100%;border-radius:13px;touch-action:none;box-shadow:0 3px 12px #542e171f;cursor:crosshair}#stage{position:relative}button,select{font:600 15px system-ui;padding:.65rem .95rem;color:inherit;background:#fcf7e9;border:1px solid #bca589;border-radius:30px;cursor:pointer}button:hover{background:#ead9bb}#start{background:#37251a;color:#fff4d9;border:1px solid #37251a;min-width:130px}#start:hover{background:#773b20}.row{margin:14px 0}.tools{justify-content:flex-start;gap:8px}#status{font:italic 18px Georgia}p{margin:.5em 0;max-width:68ch}.lab{border-top:1px solid #c5ac90;margin-top:20px;padding:14px 0;display:grid;grid-template-columns:1fr 1fr;gap:20px}input{accent-color:#24605c}input[type=range]{width:100%;cursor:pointer}label{display:block;margin:10px 0}.panel{padding:0 12px}#brain{box-shadow:none;border:1px solid #d5bd98;cursor:default;touch-action:auto}h2{font:normal 27px Georgia;margin:0}output{font-variant-numeric:tabular-nums}summary{cursor:pointer}details{margin-top:14px}
@media(min-width:850px) and (max-height:820px){main{width:min(94%,148vh)}header{margin-top:6px}h1{font-size:41px}.bar{padding:4px 0}#stage{max-width:115vh;margin:auto}}
@media(max-width:680px){.brand svg{width:42px}.brand{gap:7px}.scores{gap:7px}.bar span{font-size:12px}.lab{grid-template-columns:1fr}.tools{width:100%}button{padding:.62rem .8rem;font-size:14px}#start{min-width:98px}.label,small,.cc-home{font-size:10px}#status{font-size:16px}.panel{padding:0}header{margin:8px 0}.row{gap:7px}.bar{gap:5px}}
</style>
<body><a href="../journal/index.html#material-4" style="display:inline-block;margin:10px;color:inherit">Material toys</a><main><header>
<div class="brand"><svg class="pyro" viewBox="0 0 80 58" fill="#c49155" stroke="#432814" stroke-width="2">
<g id="wing"><path d="M37 24Q22 2 3 12Q4 29 24 31Q12 40 22 51Q36 49 37 29Z"/><circle cx="18" cy="21" r="5" fill="#f3e5bf"/><circle cx="18" cy="21" r="2"/><path d="M38 27L6 13M37 28L24 48M34 31L19 40M39 21Q37 6 29 4" fill="none"/></g><use href="#wing" transform="translate(80 0) scale(-1 1)"/><ellipse cx="40" cy="31" rx="4" ry="15" fill="#432814"/></svg><h1>@@AG:fields:h1@@</h1></div>
<a class="cc-home" href="../">⌂ Home</a></header>
<div class="bar"><div class="scores"><small class="rust">You</small><b id="you">0</b>·<b id="them">0</b><small class="teal">Volume</small></div>
<span>First to 7 &nbsp; / &nbsp; Rally <strong id="rally">0</strong> &nbsp; Best <strong id="best">0</strong></span></div>
<div id="stage"><canvas id="court" width="1350" height="720" tabindex="0" aria-label="Silk paddle court. Move the left paddle with W and S, arrow keys or a finger. Space serves or pauses."></canvas></div>
<div class="row"><div class="tools"><button id="start">@@AG:fields:button@@</button><button id="restart">@@AG:fields:button-2@@</button><button id="watch" aria-pressed="false">@@AG:fields:button-3@@</button></div><div id="status" aria-live="polite">Your silk paddle is on the left.</div></div>
<p>@@AG:fields:p@@</p>
<div class="lab"><div><h2>@@AG:fields:h2@@</h2><p id="signal">@@AG:fields:p-2@@</p>
<canvas id="brain" width="840" height="260" aria-label="Three sensors, five layers of field activity, and the motor response"></canvas>
<p id="stats"></p></div>
<div class="panel">
<div data-material="Paddle resistance">Watch a rally. A long stroke builds drag on the moving paddle.</div><label><input id="returnBend" type="checkbox" checked> Feed bend back into the next step</label><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script>
function materialGain() {return document.getElementById('returnBend').checked ? 1 : 0}
</script>
<label>@@AG:fields:label@@ <select id="body"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option></select></label>
<label>@@AG:fields:label-2@@ &nbsp; <output id="pct">90%</output><input aria-label="Branch outlet" type="range" min="0" max="100" step="5" value="@@AG:initial:valve@@" id="valve"></label>
<label><input type="checkbox" id="learn"> Keep learning from returns and misses</label>
<button id="restore">@@AG:fields:button-4@@</button>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p></details></div></div>
</main><script src="../style/pyro.js"></script><script>
'use strict'
// No tape address, reward target, word length or operation index enters the head.
const vec=n=>new Float64Array(n)
function rng(seed){
 let x=(seed+1)*7919>>>0
 return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)+.5)/4294967296
}
function normal(r){return Math.sqrt(-2*Math.log(r()))*Math.cos(6.283185307*r())}
const win=(v,i,n)=>{let b=i;for(let j=i+1;j<i+n;j++)if(v[j]>v[b])b=j;return b-i}
function soft(a,temp=1){
 const top=Math.max(...a),p=a.map(x=>Math.exp((x-top)/temp)),sum=p.reduce((s,x)=>s+x,0)
 return p.map(x=>x/sum)
}
function born(seed){
 const r=rng(seed)
 return {seed,preferences:Array.from({length:75},()=>normal(r)),g:Array.from({length:275},()=>normal(r)*.24),base:0}
}
class Head{
 constructor(body,elastic=true){
  this.body=body;this.elastic=elastic;this.w=Float64Array.from(body.g,Math.tanh)
  this.h=vec(125);this.tmp=vec(125);this.e=vec(275);this.flex=vec(275)
  this.motor=vec(11);this.old=vec(125)
 }
 reset(){
  this.h.fill(0);this.e.fill(0);this.flex.fill(0)
 }
 act(p,r,noise){
  const pref=this.body.preferences,old=this.old
  old.set(this.h)
  // 5 reflecting six-neighbour diffusion steps per operation.
  for(let i=0;i<25;i++){
   const k=i*3
   this.h[i]=Math.tanh(this.h[i]+p[0]*pref[k]+p[1]*pref[k+1]+p[2]*pref[k+2])
  }
  for(let step=0;step<5;step++){
   const a=this.h,b=this.tmp
   for(let i=0;i<125;i++){
    const y=i%25
    b[i]=(a[i]+a[i%5?i-1:i]+a[i%5<4?i+1:i]+a[y>=5?i-5:i]+a[y<20?i+5:i]+a[i>=25?i-25:i]+a[i<100?i+25:i])/7
   }
   this.h=b;this.tmp=a
  }
  for(let i=0;i<125;i++)this.h[i]=.8*old[i]+.2*this.h[i]
  // Local output synapses. Each terminal knows only its own perturbation and input.
  const motor=this.motor
  for(let j=0;j<11;j++){
   let sum=0,power=1e-18
   for(let i=0;i<25;i++){
    let k=j*25+i,x=this.h[i+100]
    sum+=(this.w[k]+this.flex[k])*x;power+=x*x
   }
   const z=noise?normal(r):0,scale=1/Math.sqrt(power)
   motor[j]=sum*scale+noise*z
   for(let i=0;i<25;i++){
    const k=j*25+i,x=this.h[i+100]*scale
    this.e[k]=.98*this.e[k]+z*x
    if(this.elastic)this.flex[k]=.8*this.flex[k]+.025*x*Math.tanh(motor[j])
   }
  }
  return {move:win(motor,0,3)-1,write:win(motor,3,2)===1,
   value:soft([motor[5],motor[6],motor[7]],.04),event:win(motor,8,3)}
 }
 pulse(reward){
  const b=this.body,delta=reward-b.base
  for(let i=0;i<275;i++){
   b.g[i]+=.01*delta*this.e[i]
   this.w[i]=Math.tanh(b.g[i])
  }
  b.base+=.05*delta
  return delta
 }
}
if(typeof module!=='undefined')module.exports={Head,born,rng,normal,soft,win}

</script><script>
;(function(root){
const runtime=false
const Base=runtime?require('../../head.js').Head:Head
const b=born(10)
const probes=[0,1,2].map(j=>{
 const h=new Base(b);h.act([0,1,2].map(i=>+(i===j)),null,0);return h.h
})
// Stress against the smallest local fresh excursion or separation between two different excursions.
function reference(type){
 return Array.from({length:125},(_,i)=>{
 const samples=probes.map(p=>p[i]).sort((a,b)=>a-b)
 return type==='gap'?Math.min(samples[1]-samples[0],samples[2]-samples[1]):Math.min(...samples.map(Math.abs))
 })
}
class Divide extends Base{
 constructor(opt={}){
  super(b);this.opt=opt;this.limit=reference(opt.type);this.reset()
 }
 reset(){
  super.reset();this.stored=Array.from({length:125},()=>[]);this.events=[]
  this.offset=new Float64Array(125);this.compliance=new Float64Array(125).fill(.2)
  this.blocked=0;this.reused=0
  this.flux={incoming:0,outgoing:0,back:0,reserve:0,error:0}
 }
 relax(){
  for(let i=0;i<125;i++){
   this.offset[i]*=.8
   this.compliance[i]=.2+.8*(this.compliance[i]-.2)
  }
 }
 act(p,r,noise){
  const flux=this.flux,open=this.opt.outlet!=null
  if(open){
   for(let i=0;i<125;i++){
    const branch=this.stored[i]
    for(let k=0;k<branch.length;k++){
     const old=branch[k],out=old*(this.opt.mask&&!this.opt.mask[i]?0:this.opt.outlet),back=(old-out)*.2
     branch[k]=old-out-back
     this.h[i]+=back
     flux.outgoing+=Math.abs(out)
     flux.back+=Math.abs(back)
     flux.reserve+=Math.abs(branch[k])-Math.abs(old)
    }
   }
  }
  const a=super.act(p,r,noise),v=this.h
  const factor=this.opt.factor??1
  const buds=[]
  for(let i=0;i<125;i++){
   const load=Math.abs(.8*v[i]),yieldAt=factor*this.limit[i]*Math.exp(this.offset[i])
   if(load>yieldAt)buds.push(i)
   if(this.opt.tune){
    const strain=(load-yieldAt)/(load+yieldAt+1e-18)
    this.offset[i]=.8*this.offset[i]+this.compliance[i]*strain
    if(this.opt.tune===2)this.compliance[i]=.8*this.compliance[i]+.2*(.1+.2*Math.abs(strain))
    if(this.opt.attenuate)v[i]*=Math.exp(-Math.max(0,this.offset[i]))
   }
  }
  if(this.opt.attenuate){this.events.push([]);return a}
  let ids=buds
  if(this.opt.radius){
   const all=new Set(buds)
   for(let i of buds)for(let j of [i%5?i-1:i,i%5<4?i+1:i,i%25>=5?i-5:i,i%25<20?i+5:i,i>=25?i-25:i,i<100?i+25:i])all.add(j)
   ids=[...all]
  }
  if(this.opt.plan)ids=this.opt.plan[this.events.length]||[]
  if(this.opt.capacity){
   ids=ids.filter(i=>{
    const bank=this.stored[i]
    if(bank.length<this.opt.capacity)return true
    const k=bank.findIndex(x=>Math.abs(x)<=this.limit[i])
    if(k<0){this.blocked++;return false}
    // Reuse a relaxed compartment. Return the small residual to the active tip before division.
    const [residue]=bank.splice(k,1)
    flux.reserve-=Math.abs(residue);flux.back+=Math.abs(residue)
    v[i]+=residue
    this.reused++
    return true
   })
  }
  this.events.push(ids)
  for(const i of ids){
   if(!this.opt.clearOnly){
    const spent=v[i]*(1-(this.opt.cross??0))
    this.stored[i].push(spent)
    flux.incoming+=Math.abs(spent);flux.reserve+=Math.abs(spent)
   }
   // New tip takes over the local contacts. The old site retains its state behind the seam.
   v[i]*=this.opt.cross??0
  }
  flux.error=Math.max(flux.error,Math.abs(flux.incoming-flux.outgoing-flux.back-flux.reserve))
  return a
 }
}
root.Divide=Divide
})(globalThis)
</script><script>
'use strict'
const {Head:Material,rng:randomSource,born:newBody}=typeof module==='undefined'?{Head,rng,born}:require('../plastic-turing/head.js')
const Branch=typeof module==='undefined'?window.Divide:require('../plastic-turing/carry/growth/divide.cjs')
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
const WIDTH=900,HEIGHT=480,LEFT=49,RIGHT=851,HALF=52,R=10
function eyes(distance){
 const z=distance/85
 const logits=[-z,1,z],m=Math.max(...logits)
 const v=logits.map(x=>Math.exp(2*(x-m))),sum=v.reduce((x,y)=>x+y)
 return v.map(x=>x/sum)
}
class Player{
 constructor(body,outlet=.9,plain=false){
  if(body.seed!==10)throw Error('Use the calibrated seed 10 sensory face')
  this.h=plain?new Material(body):new Branch({tune:2,capacity:2,outlet})
  // Share the original sensory geometry. Replace all carry contacts with the game body.
  this.h.body=body
  this.h.w.set(body.g.map(Math.tanh))
  this.begin()
 }
 begin(y=240){
  this.y=y;this.h.reset();this.v=0;this.age=0;this.sense=[0,0,0]
 }
 tick(y,r,noise=0,blind=false){
  if(this.age++%6===0){
   this.sense=blind?[0,0,0]:eyes(y-this.y)
   const action=this.h.act(this.sense,r,noise)
   this.v=action.move*355
  }
  const drag=Math.abs(HyperBench.point(this,this.v/355))
  this.y=clamp(this.y+this.v*(1-materialGain()*drag)/120,HALF,HEIGHT-HALF)
 }
}
function fly(ball){
 ball.x+=ball.vx/120;ball.y+=ball.vy/120
 if(ball.y<R){ball.y=2*R-ball.y;ball.vy=Math.abs(ball.vy)}
 if(ball.y>HEIGHT-R){ball.y=2*(HEIGHT-R)-ball.y;ball.vy=-Math.abs(ball.vy)}
}
function flight(p,r,randomMotor,learn=false,control=''){
 const speed=385+250*r(),angle=(r()-.5)*1.75
 const ball={x:LEFT,y:R+r()*(HEIGHT-2*R),vx:speed*Math.cos(angle),vy:speed*Math.sin(angle)}
 p.begin(HALF+r()*(HEIGHT-2*HALF))
 while(ball.x<RIGHT){
  if(control!=='fixed')p.tick(ball.y,randomMotor,learn?.24:0,control==='blind')
  else p.y=240
  fly(ball)
 }
 const hit=Math.abs(p.y-ball.y)<=HALF+R
 if(learn)p.h.pulse(+hit)
 return +hit
}
if(typeof module!=='undefined')module.exports={Player,flight,fly,eyes,randomSource,newBody}

</script><script>
const trained={"seed":10,"preferences":[-0.07529892687852514,1.6050435965461465,1.000842296888643,0.39304004498981515,1.2149774653118834,1.3377943382376989,0.28897283146415853,-1.2081628286580846,-0.5023312392681032,0.10717615511411897,1.3153817539556654,0.17277043084613944,1.3302526612330101,0.06469229254131485,-0.3040487009538404,-0.36939642407470424,-0.8079782943244177,-0.40794448602069866,0.33358456341287024,-0.68410862645085,-0.17403028081641359,1.2296263123833857,-0.03529847530510565,-0.4588263293291399,-0.48283145625793467,0.0029451226498149385,0.8034002970506635,2.2561872479242147,-0.9426843641179472,1.169365206430361,0.5142741648594004,2.8990698499202483,-1.1740513156516434,1.5907197066248404,2.669486204494635,1.3317184896402134,0.8020678538107187,0.3178414741029863,0.2621364925705974,-0.15424373869730829,-0.5703059645848242,0.17642556110186083,0.6859730152927453,0.972296493816789,0.24951070555423122,-1.4423067077040155,-0.2834392354071805,2.2324279974668677,-0.6763209967635752,-0.9533915389280766,-0.3350963887120483,0.7391170749179137,-1.3751900633947154,-0.5680995298766187,0.6574699919530765,-1.0161719139222007,-0.9017603430239434,0.9717460380349645,0.9566466885228591,1.2055725217339506,0.44636943003041746,0.7251903776507646,0.24306025122274422,0.38174077266834294,-1.2051570608306255,0.3982182670804419,0.14705072007829156,-2.828645059957748,0.602961818097349,0.8733037602269405,-0.5662651218873146,0.928492584360194,-2.306203134974386,1.4959933545541602,-1.0003754335452022],"g":[0.3291312456319086,0.17465076424527914,0.08986832793298809,0.40482781959484626,0.8624103698542565,0.19308059373915504,-0.36180664865224615,0.0271095299115569,-0.5653164021545581,-0.17079700337623757,-0.052689616816625574,0.28758952672822075,-0.2584138794375486,-0.3940622120988384,0.24448666043388487,-0.8725644439143044,-0.3288318455989428,-0.20938984025233806,-0.363188378399457,-0.17280556718485396,-0.16841894421352968,-0.7605987536565498,-1.0957183340269732,-0.24576127994182959,0.15075090398009877,-0.34829327007246047,-0.6576559098260544,0.12567544796341984,-0.2869293720079917,-0.018575679546317447,0.08795775408362273,0.16587868849323742,0.06323298009927679,-0.8481977709235367,-0.6703652093279355,-0.8404432977676142,-0.15516083646457038,0.13438188564934725,-0.0930886179630863,-0.4686769197924329,-0.6455725238113796,0.14864935100382706,0.9164320820276175,0.5120420176612599,-0.8222008594518184,-0.464338573768033,0.7206464214494205,0.9440163130758868,0.4439179218581668,-0.49923577502904865,0.4219536358700619,0.342031106941222,-0.3264975989989364,-0.015799459859171364,0.23135898819931422,-0.28388231395190405,0.3789348579697261,0.17985334372222841,-0.25916608975741495,0.32166834584971526,1.1615880132288148,0.12174593491131189,0.19913448013645285,0.20885270102478362,0.49113205925023357,1.058350167563176,0.23161878986125384,-0.3978260994907319,0.1430048794750741,-0.089644944558957,0.2107920738406933,0.18586555010111244,-0.2338115381964464,0.028800973002108675,-0.40893471930573744,-1.1312585454787,-0.88568184178241,-0.3050511493211599,-0.10472871708325715,-0.4005262722594351,0.30117335692278896,-0.3143055264431766,0.03070691437405876,-0.4617937023325145,-0.28480324772395355,-0.7035624197934203,-0.1318444166193979,-0.2647544174518246,-0.21904725427118218,-0.6302892840149392,-0.3868293635788091,0.22426426912617675,0.3191107724151385,0.3115461776137019,-0.6322084875371136,-0.2804855265293504,0.645169558472414,1.0918186330326327,0.36217708574773205,-0.7785186547040799,0.06032919539202785,-0.21011210546425105,-0.4459946313267536,-0.0021233510652211244,0.11389810318693494,0.17706473981957596,-0.13123643500003745,-0.3599661888910821,0.15843853933064578,-0.7253287247390986,0.47032326770584815,0.34334132472301143,-0.576117704993491,0.4166361328044958,-0.6102991405186979,0.3540053991869754,-0.6767296596222144,-0.4327881196866991,-0.0199474824197023,-0.2673662653070209,-0.3660291803442824,-0.5402851111176946,-0.7265593675047203,-0.21523763259702952,0.16882012973886654,0.5388126536557748,0.2601350378667555,-0.26410443438895853,0.11581214140244908,-0.6419376396373336,-0.20280927644318134,0.0695582728453445,-0.34694745707642705,0.029294162990592162,-0.5792608541034747,0.15932547748778078,0.13966265467787292,-0.7808491635185542,0.2617070199082317,-0.1520069953789512,0.36468837083886996,-0.3306425814770627,-0.6587880055937934,-0.5602657149169351,-0.0486379520302922,0.16665568992916296,-0.7367316334799944,-0.8269704760450791,-0.13974252418366256,0.9713118191538147,0.8630567212793363,1.0490870161689831,0.5658702991853397,0.26268010491723276,0.8265205093710386,0.3141499649896926,0.3024226206084052,0.2528991055277204,0.6048137990652577,0.516362870923627,0.6462902017975825,0.7996458087802729,0.33838605311312553,0.38043117829847645,0.5520890591161002,0.1336042425597371,-0.028813434249654754,-0.43816766553695957,0.23983566883652876,0.3025226798631475,0.6168555806943858,-0.3403957722742622,-0.760382373736927,0.3732696235900384,0.067177128674281,-0.9145129006025826,-0.5510505145096211,-0.4147547096062056,-0.3437592033505511,0.28544818000229655,0.3822790349595453,0.06447137894200815,0.5440582533185643,0.3188625139758973,0.25440667740437434,-0.4871895039506295,-0.23238543930904743,0.43913400175075484,0.33446505175915625,-0.26826322913897016,-0.7134391169796664,0.05428232582283477,0.6164099026412244,0.6729476202886585,-0.6140795439599372,-0.208782130855492,0.6796247412514702,1.1692044293460289,-0.22422601594241096,-0.9041187566232025,0.7910566966169255,0.4430754504962409,-0.2603063594402186,0.14746560223693916,0.04849917005083532,-0.41428778879909495,0.03255992754730153,0.3734815003278515,0.10815260742817495,0.4954357959182924,0.8343917841070304,0.04071131434023946,0.30135229239916267,-0.22591255132579927,0.4293373511166126,0.35055599234463075,-0.3540633640263992,-0.5058244913237627,0.11271137085308076,0.3448502557273146,0.473123528434916,-0.414877191928011,-0.980804945860876,-0.47491037281991816,0.6951126164681016,0.3575109998517647,-0.36430774879030686,0.025087989760807596,-0.06686795059170055,-0.09086026145570972,-0.5661139143488122,-0.3183159601587108,0.05946473805992254,-0.1791485755181756,-0.29661700941018093,0.17526385008801712,-0.2876084138239339,-0.2742293268596745,-0.15627527847097936,-0.15912335656911666,0.5938512245807935,0.20346180536650801,-0.25895521093366497,-0.5351080665692085,-0.12465329000516237,-0.11112852803555841,-0.5314887926291649,-0.8394263391643604,-0.24253828769218158,-0.08887696636152442,-0.8019826166345613,-0.4599604020080522,-0.0076529823986024635,0.24904362319358658,0.06844953945463426,-0.621934375810698,0.14265147458135327,-0.4099396483206546,0.07697038528629295,0.7085864391688188,-0.525675292652289,-0.08533561305755326,0.3273516648606969,-0.16650295643220528,0.23752516597531206,0.1735881734257225,0.3227436083363437,0.5078279050767912,0.7246904156293549,0.014897664191904168,0.07408856483625467,0.911380925987002,0.804977382199577,0.6073209392428407,-0.27499019458121376],"base":0.45895248283427886}
</script><script>
'use strict'
const $=id=>document.getElementById(id),court=$('court'),c=court.getContext('2d'),p=Pyro.kit(c)
const g=$('brain').getContext('2d'),ink=Pyro.kit(g),rust='#9b4626',green='#245d57'
const bg=document.createElement('canvas');bg.width=1350;bg.height=720
const b=bg.getContext('2d'),paper=Pyro.kit(b)
b.scale(1.5,1.5);c.scale(1.5,1.5);g.scale(2,2)
paper.ground(900,480,4)
function decorate(){
 const rand=randomSource(33)
 for(let side=0;side<2;side++){
  b.save();if(side){b.translate(900,480);b.rotate(Math.PI)}
  for(let i=0;i<5;i++){
   const x=75+i*165
   paper.line([[x-40,4],[x+10,9],[x+85,5],[x+130,12]],{w:1,a:.4,seed:i})
   for(let j=0;j<20;j++){
    const u=x-35+rand()*152
    paper.seg(u,6,u+6,10+rand()*8,{a:.23,w:.75})
   }
  }
  for(const x of [0,900]){
   const s=x? -1:1
   for(let k=1;k<=8;k++)paper.seg(x,0,x+s*k*18,150-k*17,{a:.22,w:.7})
   for(let k=1;k<=5;k++){
    const path=[]
    for(let i=0;i<=8;i++)path.push([x+s*k*3.4*i,k*3.4*(8-i)+Math.sin(i*2)*2])
    paper.line(path,{w:.9,a:.26,seed:k})
   }
  }
  b.restore()
 }
 for(let r of [69,74,90])paper.circle(450,240,r,{a:.22,w:.9,seed:r})
 for(let i=0;i<90;i++){
  const t=i*Math.PI/45,x=Math.cos(t),y=Math.sin(t)
  paper.seg(450+77*x,240+77*y,450+87*x,240+87*y,{w:.6,a:.16})
 }
 for(let i=0;i<680;i++){
  const t=rand()*6.283,r=68*Math.sqrt(rand())
  b.fillStyle='rgba(99,55,17,.12)';b.fillRect(450+r*Math.cos(t),240+r*Math.sin(t),1+rand(),1)
 }
 for(let j=0;j<31;j++)paper.seg(450,17+j*15,450,23+j*15,{a:.3,w:1.5,seed:j})
 for(let x of [LEFT-R,RIGHT+R])paper.seg(x,0,x,480,{w:1,a:.25})
}
decorate()
let player,other,watch=false,state='ready',left=240,target=240,score=[0,0],ball,rally=0,best=0,returns=0,flights=0,noise=randomSource(343),trail=[],dust=[],hitFlash=0
let keys=new Set(),ticks=0,serveSide=1
const message=s=>$('status').textContent=s
function fresh(){
 player=new Player($('body').selectedIndex?newBody(10):structuredClone(trained),+$('valve').value/100)
 other=new Player(structuredClone(trained))
 returns=flights=0
}
function ready(){
 state='ready';left=target=240;player.begin();other.begin()
 ball={x:450,y:240,vx:0,vy:0};trail=[];dust=[];rally=0
}
function reset(){
 score=[0,0];serveSide=1;ready();message(watch?'Two independent volumes.':'Your silk paddle is on the left.')
}
function toggle(){
 if(state==='end')reset()
 if(state==='ready'){
  if(serveSide>0)player.begin(player.y);else other.begin(left)
  const angle=(Math.random()*.95+.22)*(Math.random()<.5?-1:1)*.7
  ball.vx=serveSide*385*Math.cos(angle);ball.vy=385*Math.sin(angle)
  state='live'
 }else if(state==='live')state='pause'
 else state='live'
 message(state==='pause'?'Paused.':watch?'Two volumes in play.':'Aim with the ends of the paddle.')
}
function paddle(x,y,sign,col){
 c.save();c.translate(x,y);c.scale(sign,1)
 c.fillStyle=col;c.globalAlpha=.21;c.beginPath();c.ellipse(-5,0,9,HALF,0,0,7);c.fill();c.globalAlpha=1
 for(let k=-4;k<=4;k++)p.line([[0,-HALF],[k-6,-30],[k-8,0],[k-6,30],[0,HALF]],{col,w:1.25,seed:k+10})
 for(let j=-4;j<=4;j++)p.seg(-13+.35*j*j,j*10,1,j*10,{col,w:1})
 p.seg(0,-HALF,0,HALF,{w:4,col})
 for(let s of [-1,1]){p.ball(0,HALF*s,4);p.line([[-11,0],[-24,s*15],[-21,s*28]],{w:2})}
 p.ball(-13,0,8);p.circle(-13,0,11,{ry:14,w:1.3});p.seg(-13,-12,-13,12,{w:1})
 c.restore()
}
function moth(x,y,t){
 c.save();c.translate(x,y)
 if(ball.vx<0)c.scale(-1,1)
 const glow=c.createRadialGradient(0,0,3,0,0,28)
 glow.addColorStop(0,'rgba(255,253,194,1)');glow.addColorStop(1,'rgba(255,212,83,0)')
 c.fillStyle=glow;c.fillRect(-28,-28,56,56)
 for(const s of [-1,1]){
  c.save();c.scale(1,s*(.78+.22*Math.sin(t*.023)))
  c.beginPath();c.moveTo(6,0);c.bezierCurveTo(10,22,-3,19,-7,11);c.bezierCurveTo(-19,15,-14,2,-6,0);c.closePath()
  c.fillStyle='#ffdc7f';c.fill();c.strokeStyle='#4b2b15';c.lineWidth=1.6;c.stroke()
  p.seg(-5,1,3,15,{w:.85});p.circle(0,10,3);p.ball(0,10,1.5)
  p.line([[6,0],[11,4],[14,4]],{w:1});c.restore()
 }
 p.seg(-8,0,8,0,{w:5});p.ball(7,0,3);c.restore()
}
function point(rightWon){
 score[+rightWon]++;serveSide=rightWon?-1:1
 state=Math.max(...score)>=7?'end':'ready'
 const who=rightWon?'Right volume':watch?'Left volume':'You'
 message(state==='end'?who+(rightWon||watch?' won the match.':' won the match!'):who+' · point. Serve again.')
 ball.x=450;ball.y=240;ball.vx=ball.vy=0;trail=[];rally=0
}
function tick(){
 if(state!=='live')return
 ticks++
 if(!watch){
  const down=keys.has('s')||keys.has('arrowdown'),up=keys.has('w')||keys.has('arrowup')
  if(down||up)target=left+(Number(down)-Number(up))*540/120
  left=clamp(left+clamp(target-left,-5,5),HALF,HEIGHT-HALF)
 }else if(ball.vx<0){other.tick(ball.y,null);left=other.y}
 if(ball.vx>0)player.tick(ball.y,noise,$('learn').checked?.24:0)
 if(ticks%2===0){trail.push([ball.x,ball.y]);if(trail.length>14)trail.shift()}
 fly(ball)
 const right=ball.vx>0
 if(right?ball.x>=RIGHT:ball.x<=LEFT){
  const diff=ball.y-(right?player.y:left),hit=Math.abs(diff)<=HALF+R
  if(right){flights++;returns+=+hit;if($('learn').checked)player.h.pulse(+hit)}
  if(!hit){point(!right);return}
  rally++;best=Math.max(rally,best)
  const speed=Math.min(735,Math.hypot(ball.vx,ball.vy)*1.055+7)
  const angle=clamp(diff/(HALF+R)*1.04+ball.vy*.00038,-1.08,1.08)
  ball.vx=(right?-1:1)*speed*Math.cos(angle);ball.vy=speed*Math.sin(angle)
  ball.x=right?RIGHT:LEFT
  if(right)other.begin(left);else player.begin(player.y)
  for(let i=0;i<13;i++)dust.push({x:ball.x,y:ball.y,vx:Math.random()*5-2.5,vy:Math.random()*5-2.5,life:19})
 }
}
function draw(t){
 c.drawImage(bg,0,0,900,480)
 for(let i=1;i<trail.length;i++)p.seg(...trail[i-1],...trail[i],{w:i*.28,a:i*.024,seed:i})
 for(let d of dust){p.circle(d.x,d.y,1.3,{a:d.life/20});if(state!=='pause'){d.x+=d.vx;d.y+=d.vy;d.life--}}
 dust=dust.filter(d=>d.life>0)
 paddle(LEFT-R,left,1,rust);paddle(RIGHT+R,player.y,-1,green)
 moth(ball.x,ball.y,t)
 if(state!=='live'){
  p.label(state==='ready'?'Serve':state==='end'?'Match over':'Paused',450,185,{align:'center',size:32,bold:true})
  p.label(state==='end'?score.join('   ·   '):'Space or tap',450,310,{align:'center',size:21})
 }
 $('you').textContent=score[0];$('them').textContent=score[1]
 $('rally').textContent=rally;$('best').textContent=best
 $('start').textContent={ready:'Serve',live:'Pause',pause:'Resume',end:'Play again'}[state]
}
function activity(){
 const h=player.h;ink.ground(420,130)
 for(let i=0;i<3;i++)ink.ball(27,30+i*32,2+player.sense[i]*11)
 for(let i=0;i<125;i++){
  const x=68+Math.floor(i/25)*57+i%5*10,y=38+Math.floor(i/5)%5*13
  const v=h.h[i];ink.circle(x,y,1+Math.min(4,Math.abs(v)*65),{a:.68})
  if(v>0)ink.ball(x,y,2)
 }
 for(let i=0;i<3;i++){
  const y=30+32*i
  ink.seg(372,y,372+Math.tanh(h.motor[i])*40,y,{w:5})
 }
 ink.label('Light',10,119);ink.label('Active field',165,119);ink.label('Motor',355,119)
 $('signal').textContent=player.age?['Moving up','Holding','Moving down'][Math.sign(player.v)+1]+' · '+(h.events.at(-1)?.length||0)+' local divisions on the last decision.':'Waiting for the first flight.'
 $('stats').textContent=returns+' returns in '+flights+' incoming flights.'
}
let lastTime=0,bank=0,lastDraw=-100
function frame(t){
 bank+=Math.min(.075,(t-lastTime)/1000);lastTime=t
 while(bank>=1/120){tick();bank-=1/120}
 if(state==='live'||t-lastDraw>50){draw(t);lastDraw=t}
 if(!window.lastBrain||t-window.lastBrain>100){activity();window.lastBrain=t}
 requestAnimationFrame(frame)
}
function aim(e){const rect=court.getBoundingClientRect();target=clamp((e.clientY-rect.top)*HEIGHT/rect.height,HALF,HEIGHT-HALF)}
court.onpointerdown=e=>{court.focus({preventScroll:true});court.setPointerCapture(e.pointerId);if(state!=='live')toggle();aim(e)}
court.onpointermove=e=>{if(e.pointerType==='mouse'||e.buttons)aim(e)}
window.addEventListener('keydown',e=>{
 if(['INPUT','SELECT','SUMMARY'].includes(e.target.tagName))return
 const k=e.key.toLowerCase()
 if(k===' '){e.preventDefault();if(!e.repeat)toggle()}
 if(['w','s','arrowup','arrowdown'].includes(k)){keys.add(k);e.preventDefault()}
})
window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()))
window.addEventListener('blur',()=>{keys.clear();if(state==='live')toggle()})
$('start').onclick=toggle;$('restart').onclick=reset
$('watch').onclick=()=>{watch=!watch;$('watch').setAttribute('aria-pressed',String(watch));$('watch').textContent=watch?'Take control':'Watch both';document.querySelector('.scores small').textContent=watch?'Left':'You';reset();toggle()}
$('body').onchange=$('restore').onclick=()=>{fresh();reset()}
$('valve').oninput=()=>{player.h.opt.outlet=+$('valve').value/100;$('pct').value=$('valve').value+'%'}
fresh();reset();requestAnimationFrame(frame)

</script><script src="../style/pin.js" data-pin="#stage"></script></body></html>
