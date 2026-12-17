import {develop as parent} from './spark_episodic.mjs';
import {field} from './spark_ii.mjs';

const pair=v=>Array.isArray(v)&&v.length===2&&v.every(Number.isFinite);
const clone=structuredClone;
const blank=()=>({centre:null,scale:0,deviation:0,t:null,v:[0,0],xy:[0,0],ticks:0,
  anchors:[null,null,null,null],runs:[0,0,0,0],pending:[],rests:0});

// Local signed contacts serve as possible repeated landmarks. The address
// correction enters the existing directional field before the new write.
export function aligned(board,saved){
  const g=board.alignment,f=board.inquiry;
  const s=saved?.alignment?clone(saved.alignment):blank();
  if(!Number.isFinite(s.deviation)||s.deviation<0||!pair(s.v)||!pair(s.xy)||!Number.isSafeInteger(s.ticks)||s.ticks<0||
     !(s.centre===null||Number.isFinite(s.centre))||!Number.isFinite(s.scale)||s.scale<0||
     s.runs.length!==4||s.runs.some(x=>!Number.isSafeInteger(x)||x<0)||
     s.anchors.length!==4||s.anchors.some(a=>a&&(!Number.isFinite(a.x)||!Number.isSafeInteger(a.k)))||
     s.pending.length>g.horizon||s.pending.some(e=>!pair(e.xy)||!pair(e.shift)||!pair(e.y)))
    throw Error('Invalid alignment');
  if(Boolean(saved?.inquiry)!==Boolean(saved?.alignment))throw Error('Missing map companion');
  if(saved?.inquiry&&(s.ticks!==saved.inquiry.ticks||s.t!==saved.inquiry.time||
      s.xy.some((x,j)=>x!==saved.inquiry.xy[j])))throw Error('Map clock mismatch');
  let map=field(f,saved?.inquiry);
  function step(p,o,cut={}){
    const write=!cut.noWrite&&!cut.freeze&&!cut.disconnected;
    const dt=s.t===null?0:p.t-s.t;
    const v=p.ports?.velocity,r=p.ports?.applied_roll;
    const move=pair(v)&&!cut.disconnected&&cut.sensor!=='velocity';
    const drive=move&&pair(r)&&cut.sensor!=='applied_roll'&&dt>0&&dt<=.4;
    const lit=Number.isFinite(p.light)&&!cut.eye&&cut.sensor!=='light'&&!cut.disconnected;
    const z=cut.sensor==='accelerometer'?null:p.ports?.accelerometer?.[2];
    let light=p.light,contrast=0;
    if(lit&&!cut.fixedEye){
      const log=Math.log1p(p.light),delta=log-(s.centre??log);
      contrast=delta/(g.contrast+2*s.scale);
      light=f.units[0]*contrast;
      if(write){
        s.centre=(s.centre??log)+g.exposure*delta;
        s.scale+=g.exposure*(Math.abs(delta)-s.scale);
      }
    }
    const shift=[0,0],a=Math.exp(-dt/g.tau);
    // Compare returned velocity with decaying momentum plus delivered roll.
    // Discount unexplained motion in the effort write, never erase odometry.
    const residual=drive?v.map((u,j)=>u-a*s.v[j]-(1-a)*r[j]):[0,0];
    const excess=drive?Math.max(0,Math.hypot(...residual)-(1-a)*Math.hypot(...r)):0;
    // A hard stop can also produce a large residual. Require motion beyond
    // the passive speed envelope before treating it as an external impulse.
    const impulse=drive?Math.min(excess,Math.max(0,Math.hypot(...v)-
      a*Math.hypot(...s.v)-(1-a)*Math.hypot(...r))):0;
    const noise=g.noise+(cut.fixedNoise?0:g.margin*s.deviation);
    const external=impulse**2/(noise**2+impulse**2);
    if(write&&drive)s.deviation+=g.variation*(impulse-s.deviation);
    const ports=drive&&!cut.noBody&&external>.5?{...p.ports,applied_roll:[0,0]}:p.ports;
    s.ticks++;
    for(let i=0;i<4;i++){
      const j=i>>1,sign=i%2?1:-1;
      const contact=drive&&write&&!cut.noAnchor&&(cut.noBody||external<=.5)&&
        sign*r[j]>g.force&&Math.abs(v[j])<g.contact;
      s.runs[i]=contact?s.runs[i]+1:0;
      if(s.runs[i]!==g.repeats)continue;
      const x=s.xy[j]+dt*(s.v[j]+v[j])*.5,old=s.anchors[i];
      if(old&&s.ticks-old.k>g.repeats&&Math.abs(old.x-x)<g.radius){
        shift[j]=g.pull*(old.x-x);
        // Keep the last visit fixed, spread the new evidence along the interval.
        for(const e of s.pending)if(e.k>old.k)
          e.shift[j]+=shift[j]*(e.k-old.k)/(s.ticks-old.k);
      }
      s.anchors[i]={x:x+shift[j],k:s.ticks};
    }
    if(shift.some(Boolean)){
      const state=map.save();
      state.xy=state.xy.map((x,j)=>x+shift[j]);
      map=field(f,state);
    }
    const trace=map.step({...p,light,ports},o,cut);
    s.xy=trace.xy.slice();s.v=move?v.slice():[0,0];s.t=p.t;
    if(write&&lit&&Number.isFinite(z)&&!cut.fixedEye){
      if(s.z0==null)s.z0=z;
      s.pending.push({xy:s.xy.slice(),shift:[0,0],k:s.ticks,
        y:[Math.tanh(contrast),Math.tanh((z-s.z0)/f.units[1])]});
      if(s.pending.length>g.horizon)s.pending.shift();
    }
    return {...trace,external,shift,eye:Math.tanh(contrast)};
  }
  function consolidate(relocate=false){
    if(!s.pending.length)return 0;
    const state=map.save(),n=f.side;
    function site(xy){
      const [x,y]=xy.map(v=>Math.round(v/f.spacing));
      const c=state.sites[((x%n+n)%n)*n+(y%n+n)%n];
      return c&&c.x===x&&c.y===y?c:null;
    }
    let moved=0;
    // A wrapped site may have been cleared and written again. Only move
    // samples from the most recent uninterrupted ownership of its slot.
    const owners=new Map(), eligible=new Set();
    for(let i=s.pending.length-1;i>=0;i--){
      const e=s.pending[i],c=site(e.xy);
      const slot=e.xy.map(x=>(Math.round(x/f.spacing)%n+n)%n).join(',');
      if(!owners.has(slot))owners.set(slot,c);
      if(!c||owners.get(slot)!==c)owners.set(slot,null);
      else eligible.add(e);
    }
    if(!relocate){
      // Shrink undersampled estimates toward the replay pool. Opposite
      // transfers cancel exactly. Keep counts and motor resistance intact.
      const support=new Map();
      for(const e of eligible){
        const c=site(e.xy);
        support.set(c,(support.get(c)??0)+1);
      }
      for(let j=0;j<2;j++){
        const cells=[];
        let weight=0,total=0;
        for(const [c,count] of support){
          if(!c.count[j])continue;
          const w=Math.min(count,c.count[j])*g.sleepWeight/(g.sleepWeight+c.count[j]);
          const mean=c.sum[j]/c.count[j];
          cells.push({c,mean,w});weight+=w;total+=w*mean;
        }
        for(const {c,mean,w} of cells)c.sum[j]+=w*(total/weight-mean);
      }
      moved=support.size;
    }else for(const e of eligible){
      const src=site(e.xy),dst=site(e.xy.map((x,j)=>x+e.shift[j]));
      if(!src||!dst||src===dst||src.count.some(x=>x<=1))continue;
      for(let j=0;j<2;j++){
        src.sum[j]-=e.y[j];src.count[j]--;
        dst.sum[j]+=e.y[j];dst.count[j]++;
      }
      moved++;
    }
    map=field(f,state);s.pending=[];s.rests++;
    return moved;
  }
  return {step,consolidate,save:()=>({inquiry:map.save(),alignment:clone(s)})};
}

export function develop(board,saved){
  const {alignment,inquiry,...base}=saved??{};
  const core=parent(board,saved?base:undefined),map=aligned(board,{alignment,inquiry});
  return {save:()=>({...core.save(),...map.save()}),
    dream(mode='lifetime'){
      const ids=core.dream(mode);
      if(mode!=='none')map.consolidate();
      return ids;
    },
    sense(p,cut={}){
      const o=core.sense(p,cut),trace=map.step(p,o,cut);
      return {...o,heading:trace.heading,actions:{...o.actions,roll:[o.speed,trace.heading]},inquiry:trace};
    }};
}
