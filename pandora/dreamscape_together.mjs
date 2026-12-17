import {contact} from './prism_arena.mjs';
import {DEFAULT} from '../docs/sphero/twin.mjs';

export const starts=[[.11,.09],[.19,.09],[.15,.16]];
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);

// One packet per receiver. Distinct simultaneous codes have no scalar decode.
export function receive(rows,i){
  const codes=new Set(),bits=[0,0,0,0];
  rows.forEach(({tx,p},j)=>{
    if(i===j||!tx||distance(p,rows[i].p)>.16)return;
    codes.add(tx[0]);
    bits.forEach((v,k)=>bits[k]|=tx[k+1]);
  });
  return codes.size?[codes.size===1?[...codes][0]:null,...bits]:null;
}

// Prism's equal-mass normal impulse. Iterate wall and pair constraints
// together because separating two shells can push a third into a wall.
export function resolve(balls){
  const r=DEFAULT.radius;
  for(let pass=0;pass<96;pass++){
    let adjusted=false;
    for(const [i,a] of balls.entries()){
      for(const b of balls.slice(i+1)){
        const d=distance(a.p,b.p);
        if(d>=2*r-1e-10)continue;
        const closing=a.p.reduce((s,x,k)=>s+(x-b.p[k])*(b.v[k]-a.v[k])/d,0);
        const va=a.v.slice(),vb=b.v.slice();
        contact(a,b,false);
        adjusted=a.changed=b.changed=true;
        if(closing>1e-9){
          for(const [ball,pre] of [[a,va],[b,vb]]){
            ball.peers.add(ball===a?b.id:a.id);
            ball.event={preVelocity:pre,postVelocity:ball.v.slice(),closingSpeed:closing};
          }
        }
      }
    }
    for(const a of balls)for(const [k,max] of [.30,.23].entries()){
      const x=Math.max(r,Math.min(max-r,a.p[k]));
      if(x===a.p[k])continue;
      if((x-a.p[k])*a.v[k]<0){
        const pre=a.v.slice();
        a.v[k]*=-a.restitution;
        a.walls++;
        a.event={preVelocity:pre,postVelocity:a.v.slice(),closingSpeed:Math.abs(pre[k])};
      }
      a.p[k]=x;
      adjusted=a.changed=true;
    }
    if(!adjusted)return;
  }
  throw Error('unresolved group contact');
}

export function together(lives,keep){
  let rows=lives.map(it=>it.next());
  for(let tick=0;tick<180;tick++){
    const snapshot=rows.map(r=>r.value);
    rows=lives.map((it,i)=>it.next(receive(snapshot,i)));
    for(let sub=0;sub<20;sub++){
      const balls=rows.map((r,id)=>({...r.value,id,r:DEFAULT.radius,peers:new Set(),walls:0}));
      resolve(balls);
      rows=lives.map((it,i)=>it.next(balls[i]));
    }
  }
  rows.forEach((r,i)=>{
    if(!r.done)throw Error('short shared round');
    keep(i,r.value);
  });
}
