// A travelling sheet of signed receptor changes. Each crossing of source x,
// destination y and age z accumulates the same local coincidence law.
import {develop as parent} from './partner_thump.mjs';

export function lattice(g,saved){
  const {width:n,depth:d}=g;
  const mass=new Float64Array(n*d), joint=new Float64Array(n*n*d);
  const trail=Array.from({length:d},()=>[]);
  let prev=null,head=0;
  if(saved){
    if(saved.width!==n||saved.depth!==d||saved.trail.length!==d||
       !Number.isInteger(saved.head)||saved.head<0||saved.head>=d||
       !(saved.prev===null||saved.prev.length===n/2&&saved.prev.every(x=>x===null||Number.isFinite(x))))
      throw Error('Incompatible delay state');
    head=saved.head;
    prev=saved.prev;
    for(const [a,rows] of [[mass,saved.mass],[joint,saved.joint],...trail.map((v,i)=>[v,saved.trail[i]])]){
      for(const [i,x] of rows){
        if(!Number.isInteger(i)||i<0||i>=(Array.isArray(a)?n:a.length)||!Number.isFinite(x)||x<=0)
          throw Error('Invalid delay site');
        if(Array.isArray(a))a.push([i,x]);
        else a[i]=x;
      }
    }
  }
  function sparse(a){
    const pairs=[];
    for(let i=0;i<a.length;i++)if(a[i])pairs.push([i,a[i]]);
    return pairs;
  }
  function sense(p,cut={}){
    const now=[],active=[];
    for(const [name,scales] of g.ports){
      const values=cut.disconnected||cut.sensor===name?null:name==='light'?(cut.eye?null:[p.light]):p.ports?.[name];
      scales.forEach((unit,j)=>{
        const i=now.length,x=values?.[j];
        now.push(Number.isFinite(x)?x:null);
        if(now[i]===null||prev?.[i]==null)return;
        const u=(x-prev[i])/unit;
        if(Math.abs(u)>g.threshold)active.push([2*i+Number(u<0),Math.min(1,Math.abs(u))]);
      });
    }
    prev=now;
    // The old head is the immediately preceding sensation. Update only
    // occupied crossings. Silent outputs still count in the denominator.
    if(!cut.freeze&&!cut.noWrite){
      for(let z=0;z<d;z++){
        for(const [x,a] of trail[(head+z)%d]){
          const i=z*n+x;
          mass[i]+=a;
          for(const [y,b] of active)joint[i*n+y]+=a*b;
        }
      }
    }
    head=(head+d-1)%d;
    trail[head]=active;
    const next=Array(n).fill(0);
    if(!cut.memory&&!cut.delayMemory){
      for(let z=0;z<d;z++){
        for(const [x,a] of trail[(head+z)%d]){
          const i=z*n+x,k=a/(g.prior+mass[i]);
          for(let y=0;y<n;y++)next[y]=Math.max(next[y],k*joint[i*n+y]);
        }
      }
    }
    return next;
  }
  return {sense,save:()=>({width:n,depth:d,head,prev,trail:structuredClone(trail),
    mass:sparse(mass),joint:sparse(joint)}),bytes:mass.byteLength+joint.byteLength};
}

export function develop(board,saved){
  const {delay,...base}=saved??{},g=board.delay;
  const sheet=lattice(g,delay);
  let body=parent(board,saved?base:undefined);
  return {save:()=>({...body.save(),delay:sheet.save()}),sense(p,cut={}){
    const forecast=sheet.sense(p,cut);
    if(!cut.unplugDelay&&forecast.some(x=>x>0)){
      const state=body.save();
      forecast.forEach((v,i)=>{if(cut.muteSite!==i)state.bend[g.sites[i]]+=g.coupling*v;});
      body=parent(board,state);
    }
    return {...body.sense(p,cut),forecast};
  }};
}
