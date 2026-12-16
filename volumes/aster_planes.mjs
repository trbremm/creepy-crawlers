import {develop as survival} from './aster_survival.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const norm=v=>Math.hypot(...v);
const zeros=n=>Array(n).fill(0);
const bucket=()=>({count:0,mass:0,sum:zeros(6)});
const cell=p=>({fast:p?.fast.slice()??zeros(4),slow:p?.slow.slice()??zeros(4),
  groups:[bucket(),bucket()],plane:null,children:null});

export const answer=(plane,x)=>Number(dot(plane.axis,x)>=plane.offset);
export function randomAxis(seed){
  let z=seed>>>0;
  const uniform=()=>((z=(Math.imul(z,1664525)+1013904223)>>>0)+1)/4294967297;
  const v=zeros(6).map(()=>Math.sqrt(-2*Math.log(uniform()))*Math.cos(2*Math.PI*uniform()));
  const length=norm(v);
  return v.map(t=>t/length);
}
function visit(h,x){
  return h.children?visit(h.children[answer(h.plane,x)],x):h;
}

// Both offspring inherit the current state exactly. Future traffic changes
// their sensitivity. Only signed outcomes at this bond choose the split.
export function train(h,x,y,g,links,mode,id,depth=0){
  const drive=[y,Math.max(0,y),Math.min(0,y),0],prev=h.fast;
  h.fast=prev.map((v,k)=>v+g.elastic*(drive[k]-v)+g.spread*(dot(links[k],prev)-v));
  h.slow=h.slow.map((v,k)=>v+g.plastic*(h.fast[k]-v));
  if(h.children){
    const j=answer(h.plane,x);
    return train(h.children[j],x,y,g,links,mode,id*2+j,depth+1);
  }
  if(mode==='blocked'||depth>=g.depth||!y)return;
  const b=h.groups[Number(y>0)];
  b.count++;
  b.mass+=Math.abs(y);
  x.forEach((v,j)=>b.sum[j]+=Math.abs(y)*v);
  if(h.groups.some(v=>v.count<g.support||v.mass<g.mass))return;
  const [a,c]=h.groups.map(v=>v.sum.map(t=>t/v.mass));
  const diff=c.map((v,j)=>v-a[j]),length=norm(diff);
  if(length<g.separation)return;
  const axis=mode==='random'?randomAxis(g.seed+id*7919):diff.map(t=>t/length);
  h.plane={axis,offset:dot(axis,c.map((v,j)=>(v+a[j])/2))};
  h.children=[cell(h),cell(h)];
  return {depth,plane:h.plane,centres:[a,c],support:h.groups.map(v=>v.count)};
}

export function connections(g){
  return g.vertices.map((x,i)=>{
    const row=g.vertices.map((y,j)=>i===j?0:1/norm(x.map((v,k)=>v-y[k])));
    const sum=row.reduce((s,v)=>s+v,0);
    return row.map(v=>v/sum);
  });
}
const vec=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(Number.isFinite);
export function develop(board,saved){
  const g=board.reader,links=connections(g),n=board.bonds.length;
  const {trees,...base}=saved??{};
  const roots=saved?structuredClone(trees):board.bonds.map(()=>cell());
  function valid(h,d){
    return h&&vec(h.fast,4)&&vec(h.slow,4)&&h.groups?.length===2&&
      h.groups.every(v=>Number.isSafeInteger(v.count)&&v.count>=0&&Number.isFinite(v.mass)&&v.mass>=0&&vec(v.sum,6))&&
      (h.children===null?h.plane===null:d<g.depth&&vec(h.plane?.axis,6)&&
        Math.abs(norm(h.plane.axis)-1)<1e-8&&Number.isFinite(h.plane.offset)&&
        h.children.length===2&&h.children.every(c=>valid(c,d+1)));
  }
  if(roots?.length!==n||!roots.every(h=>valid(h,0)))throw Error('invalid partition');
  let core=survival(board,saved?base:undefined),sleep=base.survival?.sleep??[];
  let last=base.aster?.last;
  const xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>[0,1].map(j=>(xyz[b][j]-xyz[a][j])/l));
  // Back-project the surviving contribution into the same body plane as velocity.
  const [u,v]=[0,1].map(k=>axes.map(x=>x[k]));
  const xx=dot(u,u),xy=dot(u,v),yy=dot(v,v),det=xx*yy-xy*xy;
  if(!(det>0))throw Error('missing planar span');
  function context(effect,roll){
    const a=dot(u,effect),b=dot(v,effect);
    const vector=[(a*yy-b*xy)/det,(b*xx-a*xy)/det];
    return [...last,...roll].map(t=>t/board.body.drive)
      .concat(vector.map(t=>t/(norm(vector)+.01)));
  }
  return {save:()=>({...core.save(),trees:structuredClone(roots)}),
    sense(sample,cut={}){
      const {replay,...r}=core.sense(sample,{...cut,record:true});
      const events=[],observations=[];
      let pressure=0;
      const state=core.save();
      if(replay&&r.wakes.length&&!cut.freeze){
        const {key,face,read,target}=replay;
        const matches=sleep.filter(h=>h.away&&dot(key,h.key)/dot(key,key)>=board.resonance.return_at);
        if(matches.length!==r.wakes.length)throw Error('wrong return');
        const responses=zeros(n);
        const returns=matches.map(h=>{
          const projection=dot(h.direction,key);
          const effect=read.map((gain,i)=>gain*h.amplitude[i]*projection);
          const x=context(effect,sample.ports.applied_roll);
          roots.forEach((root,i)=>responses[i]+=visit(root,x).slow[3]*effect[i]);
          return {x,effect};
        });
        // Read every simultaneous return before any outcome is used.
        roots.forEach((root,i)=>{
          const force=cut.muteTree?0:g.coupling*Math.tanh(responses[i]/returns.length);
          state.bend[i]-=state.seams.sign[i]*force;
          pressure+=Math.abs(force);
        });
        for(const {x,effect} of returns){
          const credit=effect.map((e,i)=>{
            const error=target[i]-read[i]*dot(face[i],key);
            return ((error+e)**2-error**2)/((error+e)**2+error**2+board.timing.floor);
          });
          if(cut.record)observations.push({x,credit});
          if(!cut.lock)roots.forEach((root,i)=>{
            const mode=cut.random?'random':cut.blocked?'blocked':'learn';
            const event=train(root,x,credit[i],g,links,mode,n+i);
            if(event)events.push({bond:i,...event});
          });
        }
        if(pressure)core=survival(board,state);
      }
      last=state.aster.last;
      sleep=state.survival.sleep;
      return {...r,partition:{events,pressure,observations}};
    }};
}
