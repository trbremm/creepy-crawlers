import {develop as survival} from './aster_survival.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const cell=parent=>({fast:parent?.fast.slice()??[0,0,0,0],
  slow:parent?.slow.slice()??[0,0,0,0],strain:0,children:null});
const average=x=>x.reduce((s,v)=>s+v,0)/x.length;
const valid=x=>Array.isArray(x)&&x.length===4&&x.every(v=>Number.isFinite(v)&&Math.abs(v)<=1);

export function develop(board,saved){
  const g=board.reader, n=board.bonds.length;
  const {trees,...base}=saved??{};
  const roots=saved?structuredClone(trees):board.bonds.map(()=>cell());
  function check(h,d){
    return h&&valid(h.fast)&&valid(h.slow)&&Number.isFinite(h.strain)&&h.strain>=0&&
      (h.children===null||d<g.depth&&Array.isArray(h.children)&&h.children.length===2&&
        h.children.every(c=>check(c,d+1)));
  }
  if(!Array.isArray(roots)||roots.length!==n||!roots.every(h=>check(h,0)))
    throw Error('invalid reader');
  const links=g.vertices.map((x,i)=>{
    const row=g.vertices.map((y,j)=>i===j?0:1/Math.hypot(...x.map((v,k)=>v-y[k])));
    const sum=row.reduce((s,v)=>s+v,0);
    return row.map(v=>v/sum);
  });
  const ports=g.ports.flat();
  let core=survival(board,saved?base:undefined),sleep=base.survival?.sleep??[];
  function split(h){h.children=[cell(h),cell(h)];}
  function fill(h,d){
    if(d===g.depth)return;
    split(h);
    for(const child of h.children)fill(child,d+1);
  }
  const benefit=(error,effect)=>{
    const omitted=(error+effect)**2,actual=error**2;
    return (omitted-actual)/(omitted+actual+board.timing.floor);
  };
  // Each node asks whether withholding its own projection reduces error.
  // Children inherit the deformation but accumulate independent strain.
  function learn(h,d,values,error,limit,events,i,path){
    const value=values.reduce((s,v)=>s+v,0),b=benefit(error,value);
    const mid=values.length/2;
    const halves=values.length>1?[values.slice(0,mid),values.slice(mid)]:null;
    const answers=halves?halves.map(v=>benefit(error,v.reduce((s,x)=>s+x,0))):[b,b];
    const drive=[b,answers[0],answers[1],g.distal?0:b];
    const old=h.fast;
    h.fast=old.map((v,k)=>v+g.elastic*(drive[k]-v)+g.spread*(dot(links[k],old)-v));
    h.slow=h.slow.map((v,k)=>v+g.plastic*(h.fast[k]-v));
    if(h.children){
      h.children.forEach((c,j)=>learn(c,d+1,halves[j],error,limit,events,i,path+j));
    }else if(d<limit){
      const opposing=answers[0]*answers[1]<0&&Math.min(...answers.map(Math.abs))>g.conflict;
      h.strain=h.strain*g.retention+Number(opposing);
      if(h.strain>=g.threshold){
        events.push({bond:i,path,answers,strain:h.strain,inherited:h.slow.slice()});
        split(h);
      }
    }
  }
  // The earlier state reads the current signal before today's consequence.
  function read(h,values,swap){
    if(!h.children)return (g.distal?h.slow[3]:average(h.slow))*values.reduce((s,v)=>s+v,0);
    const mid=values.length/2;
    return read(h.children[swap?1:0],values.slice(0,mid),swap)+
           read(h.children[swap?0:1],values.slice(mid),swap);
  }
  return {save:()=>({...core.save(),trees:structuredClone(roots)}),
    sense(sample,cut={}){
      if(cut.prebuilt&&!saved&&roots[0].children===null)roots.forEach(h=>fill(h,0));
      const {replay,...r}=core.sense(sample,{...cut,record:true});
      const events=[];
      let pressure=0;
      if(replay&&r.wakes.length&&!cut.freeze){
        const {key,face,read:gains,target}=replay;
        const state=core.save();
        const matches=sleep.filter(h=>h.away&&dot(key,h.key)/dot(key,key)>=board.resonance.return_at);
        if(matches.length!==r.wakes.length)throw Error('wrong return');
        const limit=cut.blocked?0:cut.shallow?1:g.depth;
        roots.forEach((root,i)=>{
          const error=target[i]-gains[i]*dot(face[i],key);
          const signals=matches.map(h=>ports.map(j=>gains[i]*h.amplitude[i]*h.direction[j]*key[j]));
          const response=average(signals.map(v=>read(root,v,cut.swap)));
          const strain=cut.muteTree?0:g.coupling*Math.tanh(response);
          state.bend[i]-=state.seams.sign[i]*strain;
          pressure+=Math.abs(strain);
          if(!cut.lock)for(const v of signals)learn(root,0,v,error,limit,events,i,'');
        });
        if(pressure)core=survival(board,state);
        sleep=state.survival.sleep;
      }else sleep=core.save().survival.sleep;
      return {...r,nested:{events,pressure}};
    }};
}
