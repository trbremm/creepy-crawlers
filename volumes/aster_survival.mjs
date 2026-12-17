import {develop as timing} from './aster_timing.mjs';
import {estimate,checkSummary} from './aster_resonance.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

// The kernel uses ratios of surviving forecast amplitudes. The history
// contains only (amplitude, absolute consequence) pairs.
export function develop(board,saved){
  const {survival:old,...base}=saved??{};
  const g=board.resonance, a=board.aster, law=board.timing;
  const n=board.bonds.length, m=1+2*a.order;
  const state=saved?structuredClone(old):{sleep:[],history:[]};
  if(!state||!Array.isArray(state.sleep)||!Array.isArray(state.history)||
     state.sleep.length+state.history.length>g.capacity||
     state.history.some(h=>!vector(h,2)||h[0]<=0||h[1]<0||h[1]>1)||
     state.sleep.some(h=>!vector(h.tag,7)||!vector(h.key,m)||!vector(h.direction,m)||
       !vector(h.amplitude,n)||typeof h.away!=='boolean'||
       Object.keys(h).sort().join()!=='amplitude,away,direction,key,tag'))
    throw Error('invalid survival checkpoint');
  checkSummary(state,g,'log-64');
  let wakes;
  function update({s,cut,key,face,read,target,actual,gain,tag}){
    const eta=a.rate*gain/dot(key,key);
    const recall=face.map(v=>dot(v,key));
    const survivors=[],change=tag.map(()=>0);
    for(const h of state.sleep){
      const similarity=dot(key,h.key)/dot(key,key);
      if(similarity<g.depart)h.away=true;
      const projection=dot(h.direction,key);
      if(h.away&&similarity>=g.return_at){
        // No current outcome in the weight. This is the change in forecast
        // caused by the surviving write after all intervening contractions.
        const effect=read.map((r,i)=>r*projection*h.amplitude[i]);
        const strength=Math.max(g.minimum,Math.sqrt(dot(effect,effect)/n));
        const {local,pool}=estimate(state.history,strength,g,state.summary);
        const ratio=Math.min(2,(local+law.floor)/(pool+law.floor));
        const weight=cut.equal?1:cut.inverse?2-ratio:ratio;
        const omitted=target.reduce((sum,y,i)=>sum+
          (y-read[i]*recall[i]+effect[i])**2,0)/n;
        const credit=(omitted-actual)/(omitted+actual+law.floor);
        wakes.push({strength,similarity,credit,omitted,actual,weight,local,pool});
        change.forEach((v,j)=>change[j]+=weight*credit*h.tag[j]);
      }else{
        h.direction=h.direction.map((v,j)=>v-eta*projection*key[j]);
        survivors.push(h);
      }
    }
    if(wakes.length&&!cut.lock){
      s.weights=s.weights.map((v,j)=>Math.max(-law.limit,
        Math.min(law.limit,v+law.rate*change[j]/wakes.length)));
      for(const h of wakes)state.history.push([h.strength,Math.abs(h.credit)]);
    }
    survivors.push({key,tag,direction:key.slice(),away:false,
      amplitude:target.map((y,i)=>eta*(y-recall[i]))});
    if(survivors.length+state.history.length>g.capacity)throw Error('twin trace storage exhausted');
    state.sleep=survivors;
  }
  const core=timing(board,saved?base:undefined,{update});
  // Fixed integration grid for the inherited solver, independent of packet
  // timestamps. Only this adapter and the inherited physics need a clock.
  let grid=base.time??null;
  return {save:()=>({...core.save(),survival:structuredClone(state)}),
    sense({velocity,light,ports},cut={}){
      if(cut.flat||cut.parent)throw Error('survival requires oriented writes');
      wakes=[];
      grid=grid===null?0:Math.round(grid*10+1)/10;
      const r=core.sense({t:grid,velocity,light,ports},cut);
      if(!r.timing&&!cut.freeze)state.sleep=[];
      return {...r,wakes};
    }};
}
