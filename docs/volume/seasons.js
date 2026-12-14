// The same water schedule and energy costs run in selection and in the toy.
const Seasons=(()=>{
const {PI,cos,sin,max}=Math
const rng=seed=>()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
function course(seed,kind,count=32,force=null){
  const r=rng(seed),events=[]
  let weak=r()<.5
  for(let i=0;i<count;i++){
    if(i>0&&i%4===0)weak=!weak
    const dim=force??weak,polyp=kind==='polyp'
    const angle=r()*2*PI
    const danger=r()<.68
    events.push({cue:polyp ? .5+Math.floor(3*r())+.24*(r()-.5):[cos(angle),sin(angle),0],
      power:(dim?(polyp ? .023:.033):.81)*(.8+.4*r())*(polyp&&!danger ? .18:1),
      danger,clearance:2.22+.24*r(),duration:polyp?34:44})
  }
  return {events,roll:2*PI*r()}
}
function advance(b,e,i){
  const polyp=b.kind==='polyp', x=b.xyz
  b.step(polyp&&i>=8?null:e.cue,e.power)
  const work=b.drive.reduce((s,v)=>s+v,0)/b.drive.length
  if(polyp){
    const hit=i===10&&e.danger&&b.length[0]+b.length[1]+b.length[2]>e.clearance
    return {hit,work,advance:0,loss:.018+.06*work+(hit?1.7:0)}
  }
  const advance=(b.xyz[0]-x[0])*e.cue[0]+(b.xyz[1]-x[1])*e.cue[1]
  return {hit:false,advance,work,loss:.012+.035*max(0,1-advance)+.012*work}
}
return {course,advance}
})()
if(typeof module==='object')module.exports=Seasons
