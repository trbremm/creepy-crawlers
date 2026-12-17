// The waking volume supplies both the forecast error and the actual action.
// Rest rehearses individual transitions on a disposable copy. Only the two
// Aster prediction faces cross back into the waking field.
import {develop as aster} from './yang.mjs';

const pair=x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite);
export function develop(grow,board,saved){
  const {sleep:old,...base}=saved??{};
  const {capacity,budget}=board.sleep;
  const s=structuredClone(old??{events:[],ticks:0,rests:0});
  if(![s.ticks,s.rests].every(x=>Number.isSafeInteger(x)&&x>=0)||
     !Array.isArray(s.events)||s.events.length>capacity||
     s.events.some((e,i)=>![e.prior,e.roll,e.velocity].every(pair)||
       !Number.isFinite(e.error)||e.error<0||!(e.dt>0&&e.dt<=.4)||
       !Number.isSafeInteger(e.tick)||e.tick>(s.ticks)||e.tick<=(s.events[i-1]?.tick??0)))
    throw Error('Invalid motion replay checkpoint');
  let core=grow(board,saved?base:undefined), time=base.time, last=time==null?null:base.aster.last;
  function sense(p,cut={}){
    const out=core.sense(p,cut);
    s.ticks++;
    const {velocity,applied_roll:roll}=p.ports;
    if(!cut.freeze&&last&&Number.isFinite(out.aster.error)){
      s.events.push({tick:s.ticks,error:out.aster.error,dt:p.t-time,
        prior:last.slice(),roll:roll.slice(),velocity:velocity.slice()});
      if(s.events.length>capacity)s.events.shift();
    }
    last=velocity?.slice();
    time=p.t;
    return out;
  }
  function dream(mode='cycle'){
    if(!['none','priority','uniform','cycle'].includes(mode))throw Error('Unknown dream mode');
    if(mode==='none'||!s.events.length)return [];
    const n=Math.min(budget,s.events.length);
    const high=mode==='uniform'?0:mode==='cycle'?Math.floor(n/2):n;
    const surprise=[...s.events].sort((a,b)=>b.error-a.error).slice(0,high);
    const ordinary=s.events.filter(e=>!surprise.includes(e));
    const spaced=Array.from({length:n-high},(_,i)=>
      ordinary[Math.floor((i+.5)*ordinary.length/(n-high))]);
    const chosen=[...spaced,...surprise];
    const waking=core.save();
    for(const e of chosen){
      const copy=structuredClone(waking);
      copy.aster.last=e.prior.slice();
      const shadow=aster(board,copy);
      shadow.sense({t:copy.time+e.dt,light:0,velocity:e.velocity,
        ports:{velocity:e.velocity,applied_roll:e.roll}},{eye:true});
      const {even,odd}=shadow.save().aster;
      Object.assign(waking.aster,{even,odd});
    }
    core=grow(board,waking);
    s.events=[];
    s.rests++;
    return chosen.map(e=>e.tick);
  }
  return {sense,dream,save:()=>({...core.save(),sleep:structuredClone(s)})};
}
