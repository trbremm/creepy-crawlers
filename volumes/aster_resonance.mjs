import {develop as timing} from './aster_timing.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

// Kernel regression on actual return ages in seconds. No preferred delay.
export function estimate(history,age,g){
  const pool=history.length?history.reduce((s,h)=>s+h[1],0)/history.length:0;
  let total=g.prior*pool, mass=g.prior;
  for(const [a,y] of history){
    const w=Math.exp(-.5*(Math.log(age/a)/g.bandwidth)**2);
    total+=w*y;
    mass+=w;
  }
  return {pool,local:total/mass};
}

export function develop(board,saved){
  const {resonance:old,...base}=saved??{};
  const g=board.resonance, a=board.aster, law=board.timing;
  const n=board.bonds.length, m=1+2*a.order;
  const state=saved?structuredClone(old):{sleep:[],history:[],evictions:0};
  if(!state||!Array.isArray(state.sleep)||!Array.isArray(state.history)||
     state.sleep.length>g.capacity||state.history.length>g.capacity||
     !Number.isSafeInteger(state.evictions)||state.evictions<0||
     state.history.some(h=>!vector(h,2)||h[0]<=0||h[1]<0||h[1]>1)||
     state.sleep.some(h=>!vector(h.tag,7)||!vector(h.key,m)||!vector(h.direction,m)||
       !vector(h.amplitude,n)||typeof h.away!=='boolean'||!Number.isFinite(h.t)||
       h.t>base.time||!Number.isSafeInteger(h.steps)||h.steps<0))
    throw Error('invalid dormant checkpoint');
  let wakes;
  function update({s,cut,key,face,read,target,actual,gain,t,tag}){
    const eta=a.rate*gain/dot(key,key);
    const recall=face.map(v=>dot(v,key));
    const survivors=[],change=tag.map(()=>0);
    for(const h of state.sleep){
      const similarity=dot(key,h.key)/dot(key,key);
      if(similarity<g.depart)h.away=true;
      const projection=dot(h.direction,key);
      h.steps++;
      if(cut.blind?h.steps===g.blind_period:h.away&&similarity>=g.return_at){
        // Delete only this write, with all subsequent inputs and gains held fixed.
        const omitted=target.reduce((sum,y,i)=>sum+
          (y-read[i]*(recall[i]-projection*h.amplitude[i]))**2,0)/n;
        const credit=(omitted-actual)/(omitted+actual+law.floor);
        const age=t-h.t;
        const {local,pool}=estimate(state.history,age,g);
        const weight=cut.flatAge?1:Math.min(2,(local+law.floor)/(pool+law.floor));
        wakes.push({born:h.t,t,age,similarity,credit,omitted,actual,weight,local,pool});
        change.forEach((v,j)=>change[j]+=weight*credit*h.tag[j]);
      }else{
        // A later rank-one write contracts the surviving direction. Its
        // per-bond amplitude stays fixed, so no second brain is required.
        h.direction=h.direction.map((v,j)=>v-eta*projection*key[j]);
        survivors.push(h);
      }
    }
    if(wakes.length&&!cut.lock){
      s.weights=s.weights.map((v,j)=>Math.max(-law.limit,
        Math.min(law.limit,v+law.rate*change[j]/wakes.length)));
      if(!cut.holdAge){
        for(const h of wakes)state.history.push([h.age,Math.abs(h.credit)]);
        state.history=state.history.slice(-g.capacity);
      }
    }
    survivors.push({key,tag,t,direction:key.slice(),steps:0,away:false,
      amplitude:target.map((y,i)=>eta*(y-recall[i]))});
    if(survivors.length>g.capacity){survivors.shift();state.evictions++;}
    state.sleep=survivors;
  }
  const memory={update};
  const core=timing(board,saved?base:undefined,memory);
  return {save:()=>({...core.save(),resonance:structuredClone(state)}),
    sense(sample,cut={}){
      if(cut.flat||cut.parent)throw Error('dormancy requires oriented writes');
      wakes=[];
      const r=core.sense(sample,cut);
      if(!r.timing&&!cut.freeze)state.sleep=[];
      return {...r,wakes};
    }};
}
