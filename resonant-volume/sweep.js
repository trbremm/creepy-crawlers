const {field,read}=require('./field')
const rows=[]
function run(twist,mode='RG',n=64,steps=24,fine=false){
  const f=field({twist,fine})
  const trace=Array.from({length:steps},(_,i)=>read(f,i/steps,n,8,mode))
  const mean=trace.reduce((a,b)=>a+b)/steps
  const pp=Math.max(...trace)-Math.min(...trace)
  console.log(twist,mode,n,steps,fine,mean.toExponential(5),pp.toExponential(5))
  rows.push({twist,mode,n,steps,fine,mean,pp,trace})
}
for(const angle of [5,9,13]){
  run(angle)
  run(angle,'GR')
  run(angle,'overlay')
  run(angle,'RG',128)
  run(angle,'RG',64,48)
  run(angle,'RG',64,24,true)
  run(angle,'RG',128,24,true)
}
require('fs').writeFileSync('sweep.json',JSON.stringify(rows,null,2))
