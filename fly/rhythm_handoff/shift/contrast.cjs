'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const rows=[];
for(const n of [1,2,3]){
  const f=require('./neural.cjs')(require('./s'+n+'.json'));
  for(const [strength,second] of [[.12,null],[.36,null],[.6,null],[.36,1],[.36,-1]]){
    const values=[];
    for(let i=0;i<120;i++){
      const spot=d=>Math.exp(-.5*((((d+18)%12)-6)/.55)**2);
      const frame=t=>Array.from({length:12},(_,k)=>{
        const d=k-i/10;
        return {v:.05+strength*spot(d-t)+(second?strength*spot(d-4.5-second*t):0)};
      });
      const a=frame(0),b=frame(.04),u=f(a,b);
      const reflect=r=>[r[0],...r.slice(1).reverse()];
      assert(Math.abs(f(reflect(a),reflect(b))+u)<1e-10);
      assert(Math.abs(f(b,a)+u)<1e-10);
      assert.equal(f(a,a),0);
      assert(Math.abs(f(a.slice(1).concat(a[0]),b.slice(1).concat(b[0]))-u)<1e-10);
      values.push(u);
    }
    rows.push({n,strength,second,mean:values.reduce((s,x)=>s+x,0)/values.length,
      min:Math.min(...values),max:Math.max(...values)});
  }
}
fs.writeFileSync('contrast.json',JSON.stringify(rows,null,2));
console.log(rows.map(r=>+r.mean.toFixed(5)));
