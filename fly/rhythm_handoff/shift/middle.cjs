'use strict';
const assert=require('node:assert/strict');
module.exports=(name,n)=>{
  const model=require('./s'+n+'.json'),dark=model.bias.map(Math.tanh);
  const encode=require('./neural.cjs').encoder(model);
  if(name==='divide'||name==='constant'){
    const {offset,weight}=require('./gain'+n+'.json')[name];
    const estimate=require('./neural.cjs')(model);
    return (a,b)=>{
      let energy=0;
      if(weight)for(const cell of encode(b))for(let j=0;j<16;j++)energy+=(cell[j]-dark[j>>1])**2;
      return estimate(a,b)/(offset+weight*energy/192);
    };
  }
  const shape=name.slice(0,-1),order=Number(name.slice(-1));
  const {kernels:[l,r,m],tests}=require('./middle'+n+'.json')[shape];
  const {weights:w,example}=tests[order-2];
  const tree=shape==='equal'||shape==='pascal';
  const project=(a,row)=>{
    if(tree)return a[row.indexOf(1)];
    const v=new Float64Array(16);
    for(let i=0;i<12;i++)for(let j=0;j<16;j++)v[j]+=row[i]*a[i][j];
    return v;
  };
  function cell(x,y){
    let sum=0;
    for(let j=0;j<8;j++){
      const k=2*j,z=dark[j],a=x[k],b=x[k+1],c=y[k],d=y[k+1];
      let coeff=w[j];
      if(order>=3)coeff+=w[j+8]*((a+b+c+d)/4-z);
      if(order===4)coeff+=w[j+16]*((a-z)**2+(b-z)**2+(c-z)**2+(d-z)**2)/4;
      sum+=coeff*(a*d-b*c);
    }
    return sum;
  }
  function estimate(past,present){
    const a=encode(past),b=encode(present);
    let sum=0;
    for(let i=0;i<36;i++){
      const v=cell(project(a,l[i]),project(b,r[i]));
      sum+=m[i]*(tree?(v+cell(project(a,r[i]),project(b,l[i])))/2:v);
    }
    return sum;
  }
  const [a,b]=model.sample.slice(0,2).map(r=>r.map(v=>({v})));
  assert(Math.abs(estimate(a,b)-example)<1e-4);
  return estimate;
};
