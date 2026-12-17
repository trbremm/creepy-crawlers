import {develop as timing} from './aster_timing.mjs';

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

// Kernel regression on actual return ages in seconds. No preferred delay.
export function estimate(history,age,g,summary){
  if(summary)return folded(history,age,g,summary);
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
  checkSummary(state,g,'delay-10');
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
        const {local,pool}=estimate(state.history,age,g,state.summary);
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
// Sleep folds completed returns only. Pending directions and tissue stay live.
// Delay has a physical tick. Strength is continuous, so retain four additional
// moments of log strength for both counts and credits in each narrow bin.
export function checkSummary(state,g,kind){
  const s=state.summary;
  if(s===undefined)return;
  if(!s||s.kind!==kind||g.summary!==kind||!Array.isArray(s.rows)||
     !Number.isSafeInteger(s.count)||s.count<0||s.rows.length>g.capacity)
    throw Error('invalid summary');
  let n=0,last=-Infinity;
  for(const row of s.rows){
    if(!vector(row,kind==='delay-10'?3:11))throw Error('invalid bin');
    const [key,count,sum]=row;
    if(!Number.isSafeInteger(key)||key<=last||!Number.isSafeInteger(count)||count<=0||
       sum<0||sum>count||(kind==='delay-10'?key<=0:Math.abs(key)>50000))
      throw Error('invalid summary key or mass');
    for(let i=3;i<row.length;i++){
      if(Math.abs(row[i])>count*(1/127)**Math.floor((i-1)/2))throw Error('invalid moment');
    }
    n+=count;
    last=key;
  }
  if(n!==s.count)throw Error('summary count mismatch');
}

export function consolidate(memory,board){
  const state=memory.resonance??memory.survival;
  const kind=memory.resonance?'delay-10':'log-64';
  const g=board.resonance;
  if(!state||g.summary!==kind)throw Error('missing sleep supplier');
  checkSummary(state,g,kind);
  const bins=new Map((state.summary?.rows??[]).map(row=>[row[0],row.slice()]));
  for(const [a,y] of state.history){
    if(!(a>0&&Number.isFinite(a)&&y>=0&&y<=1))throw Error('invalid return');
    const k=kind==='delay-10'?Math.round(10*a):Math.round(64*Math.log(a));
    if(kind==='delay-10'&&Math.abs(a-k/10)>1e-8)throw Error('off-grid delay');
    if(!bins.has(k))bins.set(k,[k,...Array(kind==='delay-10'?2:10).fill(0)]);
    const row=bins.get(k);
    const delta=kind==='delay-10'?0:Math.log(a)-k/64;
    let power=1;
    for(let i=1;i<row.length;i+=2){
      row[i]+=power;
      row[i+1]+=power*y;
      power*=delta;
    }
  }
  const summary={kind,count:(state.summary?.count??0)+state.history.length,
    rows:[...bins.values()].sort((a,b)=>a[0]-b[0])};
  checkSummary({summary},g,kind);
  state.summary=summary;
  state.history=[];
}

// Taylor coefficients of exp(-(z-delta)^2/(2*b^2)) at delta=0.
function folded(history,age,g,s){
  let global=0,mass=0,total=0;
  const inv=1/(g.bandwidth*g.bandwidth);
  for(const row of s.rows){
    const z=s.kind==='delay-10'?Math.log(age/(row[0]/10)):Math.log(age)-row[0]/64;
    global+=row[2];
    let prev=0,w=Math.exp(-.5*z*z*inv);
    for(let j=0;2*j+2<row.length;j++){
      mass+=w*row[2*j+1];
      total+=w*row[2*j+2];
      const next=(z*w-prev)*inv/(j+1);
      prev=w;
      w=next;
    }
  }
  for(const [a,y] of history){
    const w=Math.exp(-.5*(Math.log(age/a)/g.bandwidth)**2);
    global+=y; mass+=w; total+=w*y;
  }
  const pool=global/Math.max(1,s.count+history.length);
  return {pool,local:(g.prior*pool+total)/(g.prior+mass)};
}
