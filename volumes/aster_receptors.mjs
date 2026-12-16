import {develop as survival} from './aster_survival.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const norm=x=>Math.hypot(...x);
const zeros=n=>Array(n).fill(0);
const scaled=x=>x.map(v=>v/Math.sqrt(1+dot(x,x)));
const clamp=x=>Math.max(-1,Math.min(1,x));
const widths=[4,2,8,12,5];
const bud=n=>({fast:zeros(n),slow:zeros(n),gain:0,variance:0});
const surface=()=>({base:0,support:0,buds:widths.map(bud),organ:null});
const finite=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(Number.isFinite);
function valid(s){
  const k=s?.organ?.k;
  return s&&Number.isFinite(s.base)&&Number.isSafeInteger(s.support)&&s.support>=0&&
    (s.organ===null||(Number.isInteger(k)&&k>=0&&k<widths.length&&finite(s.organ.axis,widths[k])))&&
    s.buds?.length===widths.length&&s.buds.every((b,i)=>finite(b.fast,widths[i])&&
    finite(b.slow,widths[i])&&Number.isFinite(b.gain)&&Number.isFinite(b.variance)&&b.variance>=0);
}

export function senseField(s,fields){
  const o=s.organ;
  const response=o?clamp(dot(o.axis,fields[o.k])):0;
  return {response,outputs:[s.base,...s.buds.map((b,k)=>clamp(s.base+dot(b.slow,fields[k]))),
    clamp(s.base+response)]};
}
const evidence=b=>b.gain/Math.sqrt(b.variance+1e-10);

// One strain gradient for each exposed direction. Score the prediction made
// before this observation. Only supported buds can occupy the output port.
export function deform(s,fields,y,g,allowed){
  const {outputs}=senseField(s,fields);
  const old=s.organ?.k??-1, baseline=(y-s.base)**2;
  s.base+=g.baseline*(y-s.base);
  s.support++;
  let best=-1;
  s.buds.forEach((b,k)=>{
    const error=y-outputs[k+1],gain=baseline-error**2;
    b.gain=g.retention*b.gain+gain;
    b.variance=g.retention**2*b.variance+gain**2;
    fields[k].forEach((v,j)=>{
      b.fast[j]+=g.elastic*(error*v-b.fast[j]);
      b.slow[j]=clamp(b.slow[j]+g.plastic*b.fast[j]);
    });
    if(allowed.includes(k)&&(best<0||evidence(b)>evidence(s.buds[best])))best=k;
  });
  if(old>=0&&evidence(s.buds[old])<g.release)s.organ=null;
  if(!s.organ&&s.support>=g.support&&best>=0&&evidence(s.buds[best])>g.evidence)
    s.organ={k:best,axis:s.buds[best].slow.slice()};
  if(s.organ){
    const o=s.organ;
    o.axis=o.axis.map((v,j)=>v+g.plastic*(s.buds[o.k].slow[j]-v));
  }
  const now=s.organ?.k??-1;
  if(now!==old)return {old,now,axis:s.organ?.axis.slice()??[]};
}

export function develop(board,saved){
  const {receptors,...base}=saved??{};
  const g=board.receptors,n=board.bonds.length,xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>[0,1].map(k=>(xyz[b][k]-xyz[a][k])/l));
  const sites=saved?structuredClone(receptors):axes.map(()=>[surface(),surface()]);
  if(sites?.length!==n||sites.some(pair=>pair.length!==2||!pair.every(valid)))
    throw Error('invalid receptors');
  let core=survival(board,saved?base:undefined), prior=saved?base:core.save();
  return {save:()=>({...core.save(),receptors:structuredClone(sites)}),
    sense(sample,cut={}){
      const {replay,...r}=core.sense(sample,{...cut,record:true});
      const next=core.save(),events=[],observations=[];
      let pressure=0;
      if(replay){
        const {key,face,read,target}=replay;
        const matches=prior.survival.sleep.filter(h=>h.away&&
          dot(key,h.key)/dot(key,key)>=board.resonance.return_at);
        if(matches.length!==r.wakes.length)throw Error('wrong trace');
        const projections=matches.map(h=>dot(h.direction,key));
        const body=[...prior.aster.last,...sample.ports.applied_roll].map(x=>x/board.body.drive);
        const phase=prior.glands[0].phase-prior.glands[1].phase;
        const allowed=cut.bodyOnly?[0,1]:[0,1,2,3,4];
        for(let i=0;i<n;i++){
          const [a,b]=board.bonds[i],axis=axes[i];
          const local=[dot(body.slice(0,2),axis),dot(body.slice(2),axis)];
          const inside=[Math.tanh(prior.bend[i]),prior.familiar[i],prior.aster.fast[i],
            prior.aster.slow[i],Math.sin(phase),Math.cos(phase),
            ...prior.glands.map(h=>Math.tanh(5*(h.fluid[a]+h.fluid[b])))];
          const recall=read[i]*dot(face[i],key);
          const effects=matches.map((h,m)=>read[i]*h.amplitude[i]*projections[m]);
          // One observation per sensation, even for simultaneous returns.
          // Credit is evaluated for the joint omission of all waking traces.
          const effect=effects.reduce((s,x)=>s+x,0);
          const rel=[local[1]-local[0],Math.tanh(10*recall),Math.tanh(10*effect),
            Math.tanh(10*(recall-effect)),Math.tanh(100*recall*effect)];
          const fields=[body,local,inside,[...body,...inside],rel].map(scaled);
          const count=matches.length?2:1;
          const answers=sites[i].slice(0,count).map(s=>senseField(s,fields).response);
          const force=cut.muteReceptors||cut.freeze?0:g.coupling*Math.tanh(
            answers[0]+(answers[1]??0)*Math.tanh(10*effect));
          next.bend[i]-=next.seams.sign[i]*force;
          pressure+=Math.abs(force);
          // Target enters only after receptor responses have been read.
          const e=target[i]-recall,omitted=(e+effect)**2;
          const y=[Math.tanh(5*target[i]),(omitted-e**2)/(omitted+e**2+board.timing.floor)];
          if(cut.record)observations.push({fields,y:y.slice(0,count)});
          if(!cut.freeze&&!cut.lock)for(let job=0;job<count;job++){
            const change=deform(sites[i][job],fields,y[job],g,allowed);
            if(change)events.push({i,job,...change});
          }
        }
        if(pressure)core=survival(board,next);
      }
      prior=next;
      return {...r,growth:{events,observations,pressure}};
    }};
}
