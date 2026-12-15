const assert=require('node:assert/strict')
const {field,read}=require('./field')
for(const fine of [true,false]){
 const f=field({fine})
 for(let i=0;i<100;i++){
   const p=[Math.sin(i),Math.cos(i),i/39]
   const v=f(...p,'overlay')
   for(const mode of ['reverse','GR','RG'])assert.equal(v,f(...p,mode,0))
   assert.ok(Math.abs(v-f(...p,'overlay',0))<1e-12)
 }
}
const f=field()
assert.ok(Math.abs(read(f,.23,32,8,'GR'))<1e-14)
assert.ok(Math.abs(read(f,.23,32,8,'RG')-read(f,.355,32,8,'RG'))<1e-14)
const r=require('./probe.json')
assert.ok(r.split.every(x=>x.left>.004&&x.right<-.004&&x.rmsError<1e-12))
assert.ok(r.RG[2].magnitude>1e-6&&r.GR[2].magnitude<1e-12)
assert.ok(Math.abs(r.loops[2].lastFive)<1e-8&&r.loops[4].lastFive<-.5)
assert.ok(Math.abs(r.controls[0].end-r.loops[4].end)<.001)
assert.ok(Math.abs(r.controls[1].end-6)<.001)
console.log('Numerical checks passed')
