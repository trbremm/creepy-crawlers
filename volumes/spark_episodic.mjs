import {develop as parent, recall as sheet} from './spark_adaptive.mjs';

// The same store wraps both the isolated sheet and the embodied volume.
// Sample completed transitions from the parent's own short-term recording.
function attach(board,saved,isolated){
  const {blocks,context}=board.archive, {history,budget}=board.recall;
  const {archive,...base}=saved??{};
  const start=state=>isolated?sheet(board,state):parent(board,state);
  const memory=state=>isolated?state:state.adaptive.sheet;
  let core=start(saved?base:undefined);
  const a=archive?structuredClone(archive):{bins:[],span:history,rare:Array(board.delay.width).fill(null)};
  let tick=saved?(isolated?base:base.adaptive?.sheet)?.ticks??0:0;
  if(!Number.isSafeInteger(a.span)||a.span<history||!Number.isInteger(Math.log2(a.span/history))||
     !Array.isArray(a.bins)||a.bins.length>blocks)throw Error('Invalid archive size');
  const vector=x=>Array.isArray(x)&&x.length===board.delay.width&&x.every(Number.isFinite);
  function valid(e){
    return Number.isSafeInteger(e.tick)&&e.tick>0&&e.tick<=tick&&Number.isFinite(e.priority)&&
      typeof e.used==='boolean'&&vector(e.target)&&e.cues.length<=context&&e.cues.every(vector)&&
      e.reads.length===board.delay.width&&e.reads.every(v=>v.length===board.recall.ends.length+1&&v.every(Number.isFinite));
  }
  if(a.rare.length!==board.delay.width||a.rare.some(e=>e&&!valid(e)))
    throw Error('Invalid sensory archive');
  // A positive signed change that even the best predictor missed.
  const miss=(e,i)=>e.target[i]>0?Math.max(0,e.target[i]-Math.max(...e.reads[i])):0;
  for(const [i,b] of a.bins.entries()){
    if(!Number.isSafeInteger(b.index)||b.index<0||b.index<=(a.bins[i-1]?.index??-1)||
       ![b.peak,b.sample].every(e=>valid(e)&&Math.floor((e.tick-1)/a.span)===b.index))
      throw Error('Invalid archived episode');
  }
  // One high-disagreement transition and one near the centre of each period.
  function insert(e){
    const index=Math.floor((e.tick-1)/a.span),last=a.bins.at(-1);
    if(!last||last.index!==index){a.bins.push({index,peak:e,sample:e});return;}
    if(e.priority>last.peak.priority)last.peak=e;
    const distance=x=>Math.abs(x.tick-.5-(index+.5)*a.span);
    if(distance(e)<distance(last.sample))last.sample=e;
  }
  function record(pending){
    pending.forEach((e,i)=>{
      if(e.tick<=tick-history||!e.target.some(x=>x>=0))return;
      const episode={...e,used:false,cues:pending.slice(Math.max(0,i-context),i).map(x=>x.target)};
      insert(episode);
      e.target.forEach((value,j)=>{
        if(value>0&&miss(e,j)>(a.rare[j]?miss(a.rare[j],j):0))a.rare[j]=episode;
      });
    });
    if(a.bins.length>blocks){
      const old=a.bins;
      a.bins=[];a.span*=2;
      for(const b of old){insert(b.sample);insert(b.peak);}
    }
  }
  function sense(p,cut={}){
    const out=core.sense(p,cut);
    tick++;
    if(tick%history===0&&!cut.freeze&&!cut.noWrite)record(memory(core.save()).episodes);
    return out;
  }
  function dream(mode='lifetime'){
    if(mode==='none')return [];
    const state=core.save(),s=memory(state);
    record(s.episodes.filter(e=>e.tick>tick-tick%history));
    const all=a.bins.flatMap(b=>[b.sample,b.peak]).concat(a.rare.filter(Boolean));
    const used=new Set(all.filter(e=>e.used).map(e=>e.tick));
    if(mode==='lifetime'){
      // Equal temporal strata limit how many slots a burst can take.
      const events=new Map(all.map(e=>[e.tick,e]));
      for(const e of s.episodes)if(!events.has(e.tick))events.set(e.tick,e);
      const pool=[...events.values()].filter(e=>!used.has(e.tick)).sort((x,y)=>x.tick-y.tick);
      if(!pool.length)return [];
      const n=Math.min(budget,pool.length);
      // Reserve one replay for an unexpected change with little prior support.
      const surprise=e=>e.target.reduce((sum,_,j)=>
        sum+miss(e,j)**2/(1+s.sum[j]),0);
      const peak=pool.reduce((x,y)=>surprise(x)>=surprise(y)?x:y);
      pool.splice(pool.indexOf(peak),1);
      s.episodes=[peak,...Array.from({length:n-1},(_,i)=>{
        const group=pool.slice(Math.floor(i*pool.length/(n-1)),Math.floor((i+1)*pool.length/(n-1)));
        return i%2?group.reduce((x,y)=>x.priority>=y.priority?x:y):group[Math.floor(group.length/2)];
      })];
      core=start(state);
      mode='uniform';
    }
    const ids=core.dream(mode);
    for(const e of all)if(ids.includes(e.tick))e.used=true;
    return ids;
  }
  return {sense,dream,save:()=>({...core.save(),archive:structuredClone(a)})};
}
export const develop=(board,saved)=>attach(board,saved,false);
export const recall=(board,saved)=>attach(board,saved,true);
