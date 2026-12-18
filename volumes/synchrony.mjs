import {develop as predict} from './proprioception.mjs';

// Each motor contact writes to one address on both delay sheets.
// Pool corresponding delays across addresses sharing a physical link.
export function develop({g,sync},mode,saved){
  const {depth,retention,coherence,floor,transit}=sync;
  const blank=()=>({mass:Array(depth+1).fill(0),lag:0,ready:false});
  const s=structuredClone(saved?.timing??{noise:0,queue:[],planes:[blank(),blank()]});
  const organ=predict(g,saved?.organ);
  function observe(p,k,j){
    // A crossing can reinforce only one candidate per outgoing pulse.
    const start=j===0?transit:0;
    let first=-1;
    for(let d=0;d<=depth;d++){
      if(s.queue[d+start][j][k]>g.threshold){first=d;break;}
    }
    // A compliant mount also carries the small, real displacement of the
    // actuator face. A missing force impulse need not mean a dead link.
    const guarded=mode==='guarded'&&j===1;
    const noisy=guarded&&3*s.noise>=sync.mount*.5;
    if(first<0&&j===1&&(mode==='mount'||(guarded&&!noisy))){
      for(let d=0;d<=depth;d++){
        if(s.queue[d][j][k]>sync.mount*.5){first=d;break;}
      }
    }
    const a=p.mass;
    // Ignore weak crossings buried in the background. Age prior timing
    // evidence more slowly when only large impulses remain observable.
    const decay=noisy&&first<0?Math.sqrt(retention):retention;
    for(let d=0;d<=depth;d++)a[d]=decay*a[d]+(1-decay)*(first===d);
    p.lag=a.indexOf(Math.max(...a));
    p.ready=a[p.lag]>=floor&&a[p.lag]>=coherence*a.reduce((v,w)=>v+w,0);
    if(guarded){
      const size=Math.max(...s.queue.slice(0,depth+1).map(frame=>Math.abs(frame[1][k])));
      p.level=retention*(p.level??0)+(1-retention)*size;
      if(size<p.level*.01)p.ready=false;
    }
  }
  function step([x,effort,motor],plastic){
    if(x.length!==16||effort.length!==8||motor.length!==8||
       ![...x,...effort,...motor].every(Number.isFinite))throw Error('bad sensory frame');
    if(mode==='guarded'){
      const background=effort.map(Math.abs).sort((a,b)=>a-b)[3];
      s.noise+=(background-s.noise)/16;
    }
    s.queue.push([x,effort,motor]);
    if(s.queue.length<=depth+transit)return null;
    const command=s.queue[0][2];
    if(mode!=='off'&&(plastic||mode!=='frozen')){
      command.forEach((v,k)=>{
        if(v>0)s.planes.forEach((p,j)=>observe(p,k,j));
      });
    }
    const lags=s.planes.map(p=>p.lag);
    const valid=s.planes.map(p=>mode==='off'||p.ready);
    const ok=valid.every(Boolean);
    const r=organ.step(s.queue[lags[0]][0],command,s.queue[lags[1]][1],plastic&&ok);
    s.queue.shift();
    return {lags,valid,command,raw:r.replacement,events:ok?r.replacement:[]};
  }
  return {step,save:()=>({timing:structuredClone(s),organ:organ.save()})};
}
