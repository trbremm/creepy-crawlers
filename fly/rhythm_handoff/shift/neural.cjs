'use strict';
// The port receives two rings of samples in the existing {v,slope} format.
// Only brightness v is read. Every column uses the same eight filters.
function encoder({w,bias,g}){
  function encode(r){
    return r.map(({v},i)=>{
      const x=r[(i+11)%12].v-.05,y=v-.05,z=r[(i+1)%12].v-.05;
      const out=[];
      for(let j=0;j<g.length;j++){
        const c=bias[j]+y*w[1][j];
        out.push(Math.tanh(c+x*w[0][j]+z*w[2][j]),Math.tanh(c+z*w[0][j]+x*w[2][j]));
      }
      return out;
    });
  }
  return encode;
}
module.exports=model=>{
  const {g}=model,encode=encoder(model);
  return (past,present)=>{
    const a=encode(past),b=encode(present);
    let sum=0;
    for(let i=0;i<12;i++)for(let j=0;j<g.length;j++){
      const k=2*j;
      sum+=g[j]*(a[i][k]*b[i][k+1]-a[i][k+1]*b[i][k]);
    }
    return sum/12;
  };
};
module.exports.encoder=encoder;
