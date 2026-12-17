// Independent finite check. No learned readout supplies this reference trajectory.
const assert=require('node:assert/strict');
const {draw,xy,scan}=require('./super.cjs');
const side=48, size=side**2;
const wrap=(x,y)=>(x+side)%side + side*((y+side)%side);
const neighbours=Array.from({length:size},(_,p)=>{
  const row=[];
  for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++) if(dx||dy)
    row.push(wrap(p%side+dx,Math.floor(p/side)+dy));
  return row;
});
function encode(mask,phase) {
  const arr=new Uint8Array(size);
  const anchors=[];
  for(let i=0;i<12;i++) if(mask>>i&1) anchors.push(4*i+phase);
  for(const p of draw(anchors)) {
    const y=Math.round(p/xy(0,1));
    arr[wrap(p-xy(0,y),y)]=1;
  }
  return arr;
}
const count=new Uint8Array(size);
function step(cells,out) {
  count.fill(0);
  for(let i=0;i<size;i++) if(cells[i]) for(const q of neighbours[i]) count[q]++;
  for(let i=0;i<size;i++) {
    const n=count[i];
    out[i]=+(n===3 || (cells[i]?n===2:n===6));
  }
}
if(require.main!==module) {
  module.exports={encode,size,neighbours,step};
} else {
  // A stamp shifted to the half slot i+1/2 has parents i and i+1.
  const rotate=(m,d)=>(m>>>d | m<<(12-d))&4095;
  const next=m=>m^rotate(m,1);
  const reports=new Set();
  let stable=0;
  const checks=scan();
  for(let m=0;m<4096;m++) {
    let a=encode(m,0),b=new Uint8Array(size);
    for(let k=0;k<12;k++) {
      step(a,b);
      [a,b]=[b,a];
    }
    assert.deepEqual(a,encode(next(m),2),'12 ticks for mask '+m);
    // Eight half-steps shift the coordinate origin forward by four stamps.
    let predicted=m;
    for(let k=0;k<8;k++) predicted=next(predicted);
    const fixed=rotate(predicted,8);
    assert.equal(fixed,rotate(m,4)^rotate(m,8));
    assert.equal(fixed,rotate(fixed,4)^rotate(fixed,8));
    reports.add(fixed);
    stable+=Number(fixed===m);
  }
  console.log(JSON.stringify({checks,configurations:4096,distinctAfter96:reports.size,stable},null,2));
}
