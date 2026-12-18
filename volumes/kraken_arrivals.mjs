// Parallel speed receptors with the local normalized update in forecast.js.
// A pending trace is scored only after its own target sample arrives.
export class Bank {
  constructor({depth,links,horizons}){
    this.links=links;
    this.cells=Array.from({length:8},()=>({
      last:null,own:Array(depth).fill(0),
      heads:horizons.map(h=>({h,w:Array(depth+links.length).fill(0),queue:[]}))
    }));
  }
  observe(x,rate){
    const changes=this.cells.map((p,i)=>p.last===null?0:x[i]-p.last);
    return this.cells.map((p,i)=>{
      p.last=x[i];
      p.own.pop();
      p.own.unshift(changes[i]);
      const trace=p.own.concat(this.links.map(d=>changes[(i+d+8)%8]));
      return p.heads.map(({h,w,queue})=>{
        if(queue.length===h){
          const old=queue.shift(),u=old.trace;
          if(rate){
            const step=rate[i]*(x[i]-old.value)/(.0001+u.reduce((s,v)=>s+v*v,0));
            for(let k=0;k<w.length;k++)w[k]=Math.max(-1.5,Math.min(1.5,w[k]+step*u[k]));
          }
        }
        const value=x[i]+trace.reduce((s,v,k)=>s+v*w[k],0);
        if(!Number.isFinite(value))throw Error("Nonfinite projection");
        queue.push({value,trace});
        return value;
      });
    });
  }
  predict(x,shuffle=false){
    const b=Object.assign(Object.create(Bank.prototype),structuredClone(this));
    if(shuffle)b.links=b.links.map(d=>(3*d+16)%8);
    const predictions=b.observe(x,null);
    const direct=predictions[0].map((_,k)=>predictions.map(p=>p[k]));
    let y=direct[0];
    const rollout=[y];
    for(let i=2;i<=8;i++){
      y=b.observe(y,null).map(a=>a[0]);
      if([2,4,8].includes(i))rollout.push(y);
    }
    return {direct,rollout};
  }
}
