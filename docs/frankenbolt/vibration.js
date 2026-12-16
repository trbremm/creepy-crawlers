'use strict';
// Causal four-lag vector forecast. Share the coefficients across sensor axes.
(function(root){
  const axes=['x','y','z'];
  function centre(rows){
    const quiet=rows.filter(r=>r.t-rows[0].t<1);
    const origin=axes.map(k=>{
      const v=quiet.map(r=>r[k]).sort((a,b)=>a-b);
      return (v[Math.floor(v.length/2)]+v[Math.floor((v.length-1)/2)])/2;
    });
    return rows.map(r=>axes.map((k,j)=>r[k]-origin[j]));
  }
  function fit(traces){
    const a=Array.from({length:4},()=>Array(5).fill(0));
    for(const x of traces)for(let i=4;i<x.length;i++)for(let j=0;j<3;j++){
      const v=[1,2,3,4,0].map(l=>x[i-l][j]);
      for(let k=0;k<4;k++)for(let m=0;m<5;m++)a[k][m]+=v[k]*v[m];
    }
    const ridge=.01*a[0][0]+1e-14;
    for(let i=0;i<4;i++)a[i][i]+=ridge;
    for(let i=0;i<4;i++){
      const s=a[i][i];
      for(let k=i;k<5;k++)a[i][k]/=s;
      for(let j=0;j<4;j++)if(j!==i){
        const q=a[j][i];
        for(let k=i;k<5;k++)a[j][k]-=q*a[i][k];
      }
    }
    return a.map(row=>row[4]);
  }
  function predict(x,i,w){
    return axes.map((_,j)=>w.reduce((s,c,k)=>s+c*(x[i-k-1]?.[j]??0),0));
  }
  const sub=(v,p)=>v.map((q,i)=>q-p[i]);
  const energy=v=>v.reduce((s,a)=>s+a*a,0);
  function filter(rows,w){
    const x=centre(rows);
    return rows.map((r,i)=>{
      if(r.t-rows[0].t<1)return r;
      const [x0,y,z]=predict(x,i,w);
      return {...r,x:r.x-x0,y:r.y-y,z:r.z-z};
    });
  }
  // Three orthogonal spring loads. Only the simulated table calls this.
  function table(key,v){
    const load=Math.tanh(3*v);
    const bend=root.HyperBench?.bank(key,[load*.25,0,load]);
    return v-(bend?.[2]??0);
  }
  const api={table,centre,fit,predict,sub,energy,filter};
  if(typeof module!=='undefined')module.exports=api;
  else root.Vibration=api;
})(globalThis);
