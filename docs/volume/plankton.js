// A finite plankton pulse in the #85 channel. Beads exert a soft normal load.
// With credit disabled the nutrient diffuses away while mechanics stay identical.
const Plankton = (T=>{
  const radius=.105, da=2*Math.PI/T.N
  function birth(g,seed,mode='learn',credit=true){
    const b=T.birth(g,seed,mode), r=T.random(seed^0x712ac57b)
    b.stream=Array.from({length:10},()=>({y:1.55*(r()-.5),speed:.105+.045*r()}))
    b.beads=[]; b.pressure=new Float64Array(T.N)
    b.credit=credit; b.taken=0; b.touchTicks=0; b.first=-1
    return b
  }
  function drop(b,y,speed=.13){
    b.beads.push({x:b.x-2,y,speed,left:15,patch:-1})
  }
  function step(b,flow=1,poke=-1,drive=null){
    if(b.t%24===0 && b.t/24<b.stream.length){
      const f=b.stream[b.t/24]
      drop(b,f.y,f.speed)
    }
    b.pressure.fill(0)
    for(const f of b.beads){
      f.patch=-1
      f.x+=flow*(b.speed+f.speed)
      f.y+=flow*.045*Math.sin(b.wave*(f.x-b.x)+b.phase-b.freq*b.t)
      f.y=Math.min(T.bank(f.x,1,b)-radius,Math.max(T.bank(f.x,-1,b)+radius,f.y))
      const x=f.x-b.x-flow*b.speed, y=f.y-b.y
      const angle=Math.atan2(y,x), slot=(angle/da+T.N)%T.N
      const p=Math.floor(slot), q=(p+1)%T.N, v=slot-p
      const length=1+b.u[p]*(1-v)+b.u[q]*v
      const overlap=length+radius-Math.hypot(x,y)
      if(overlap<=0) continue
      // Approximate surface normal from the local radial slope. A tangential
      // component lets the bead slide around a bulge or into a hollow.
      const slope=(b.u[q]-b.u[p])/(da*length)
      const push=.8*overlap/(1+slope*slope)
      f.x+=push*(Math.cos(angle)+slope*Math.sin(angle))
      f.y+=push*(Math.sin(angle)-slope*Math.cos(angle))
      b.pressure[p]+=.35*push*(1-v); b.pressure[q]+=.35*push*v
      f.patch=v<.5?p:q
      if(b.first<0)b.first=b.t
      f.left--; b.touchTicks++
    }
    b.beads=b.beads.filter(f=>f.left>0 && f.x-b.x<3)
    T.step(b,flow,poke,drive)
    b.taken=b.credit ? .12*b.touchTicks : 0
    b.health+=b.taken
    return b
  }
  return {...T,birth,step,drop,radius}
})(typeof module==='undefined'?Tide:require('./tide.js'))
if(typeof module!=='undefined')module.exports=Plankton
