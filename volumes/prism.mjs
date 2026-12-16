import {develop as timing} from './aster_timing.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

import {estimate} from './aster_resonance.mjs';
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;

// Bonds meeting at a cell can exchange stress. The second field is the
// derivative with respect to a uniform perturbation of the original pulse.
export function transmit(links,gain,pulse,hops){
  const spread=a=>links.map(row=>mean(row.map(i=>a[i])));
  let response=gain.map(()=>1);
  for(let k=0;k<hops;k++){
    pulse=spread(pulse).map((v,i)=>Math.tanh(gain[i]*v));
    response=spread(response).map((v,i)=>v*gain[i]*(1-pulse[i]**2));
  }
  return {pulse,response};
}

export function develop(board,saved){
  const {prism:old,...base}=saved??{};
  const g=board.resonance, a=board.aster, law=board.timing;
  const n=board.bonds.length, m=1+2*a.order;
  const f=board.flow;
  const links=board.bonds.map(([a,b])=>board.bonds.flatMap(([u,v],i)=>
    a===u||a===v||b===u||b===v?[i]:[]));
  const state=saved?structuredClone(old):{sleep:[],history:[],evictions:0,
    gain:Array(n).fill(1),stress:Array(n).fill(0),surprise:Array(n).fill(0)};
  if(!state||!vector(state.gain,n)||state.gain.some(x=>x<f.lower||x>f.upper)||
     !vector(state.stress,n)||!vector(state.surprise,n)||
     !Array.isArray(state.sleep)||!Array.isArray(state.history)||
     state.sleep.length>g.capacity||state.history.length>g.capacity||
     !Number.isSafeInteger(state.evictions)||state.evictions<0||
     state.history.some(h=>!vector(h,2)||h[0]<=0||h[1]<0||h[1]>1)||
     state.sleep.some(h=>!vector(h.tag,7)||!vector(h.key,m)||!vector(h.direction,m)||
       !vector(h.amplitude,n)||!Number.isFinite(h.t)||
       h.t>base.time||typeof h.away!=='boolean'))
    throw Error('invalid dormant checkpoint');
  let wakes,flow;
  function update({s,cut,key,face,read,target,actual,gain,t,tag}){
    const eta=a.rate*gain/dot(key,key);
    const recall=face.map(v=>dot(v,key));
    const errors=target.map((y,i)=>y-read[i]*recall[i]);
    const stress=errors.map(v=>v*v);
    const delta=stress.map((v,i)=>state.stress[i]-v);
    const {pulse,response}=transmit(links,state.gain,delta,f.hops);
    const rates=pulse.map(v=>f.base+f.scale*Math.abs(v));
    flow={gain:mean(state.gain),response:mean(response),rate:mean(rates)};
    const survivors=[],change=tag.map(()=>0);
    for(const h of state.sleep){
      const similarity=dot(key,h.key)/dot(key,key);
      if(similarity<g.depart)h.away=true;
      const projection=dot(h.direction,key);
      if(h.away&&similarity>=g.return_at){
        const effect=h.amplitude.map((v,i)=>read[i]*projection*v);
        const strength=Math.max(1e-14,Math.sqrt(dot(effect,effect)/n));
        const {local,pool}=estimate(state.history,strength,g);
        const weight=cut.equal?1:Math.min(2,(local+law.floor)/(pool+law.floor));
        const difference=effect.map((v,i)=>(errors[i]+v)**2-stress[i]);
        const omitted=actual+mean(difference);
        const denom=omitted+actual+law.floor;
        const credit=mean(difference)/denom;
        // A uniform base rate recovers Aster's signed global credit.
        const regulated=cut.noFlowCredit?credit:dot(difference,rates)/(n*f.base*denom);
        wakes.push({born:h.t,t,strength,credit,regulated,omitted,actual,weight});
        change.forEach((v,j)=>change[j]+=weight*regulated*h.tag[j]);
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
      for(const h of wakes)state.history.push([h.strength,Math.abs(h.credit)]);
      state.history=state.history.slice(-g.capacity);
    }
    state.stress=stress;
    state.surprise=errors.map((e,i)=>f.decay*state.surprise[i]+(1-f.decay)*Math.abs(e));
    if(!cut.unit)state.gain=state.gain.map((v,i)=>{
      const step=-f.feedback*Math.log(Math.max(response[i],1e-9))+
        f.stress*(stress[i]-delta[i]+state.surprise[i]);
      return Math.max(f.lower,Math.min(f.upper,v*Math.exp(step)));
    });
    survivors.push({key,tag,t,direction:key.slice(),away:false,
      amplitude:target.map((y,i)=>eta*(y-recall[i]))});
    if(survivors.length>g.capacity){survivors.shift();state.evictions++;}
    state.sleep=survivors;
  }
  const memory={update};
  const core=timing(board,saved?base:undefined,memory);
  return {save:()=>({...core.save(),prism:structuredClone(state)}),
    sense(sample,cut={}){
      if(cut.flat||cut.parent)throw Error('dormancy requires oriented writes');
      wakes=[];flow=null;
      const r=core.sense(sample,cut);
      if(!r.timing&&!cut.freeze)state.sleep=[];
      return {...r,wakes,flow};
    }};
}
