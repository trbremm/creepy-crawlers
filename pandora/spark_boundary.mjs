import assert from 'node:assert/strict';
import {field} from './volume.mjs';
import {trial} from './trial.mjs';

const sub=(a,b)=>a.map((v,j)=>v-b[j]);
const norm=v=>Math.hypot(...v);
const along=(v,r)=>(v[0]*r[0]+v[1]*r[1])/norm(r);
const deg=h=>Math.round(h*180/Math.PI);
const gap=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))*180/Math.PI;

export function study(grow,{board,seed,arena,trace,probe}){
  const g=board.inquiry, noise=[], events=[];
  const place=v=>v.map(x=>Math.round(x/g.spacing));
  function* run(departure){
    const shadow=field(g),seen=new Set();
    let prev,first,last,key,returns=0,writes=0,changed=0,peak=0;
    let pending;
    const cut={departure,inspect(p,parent,actual){
      const pre=shadow.save();
      const out=shadow.step(p,parent,{departure});
      assert.deepEqual(out,actual);
      const r=p.ports.applied_roll;
      if(!norm(r))return;
      writes++;
      const from=place(pre.xy),to=place(out.xy);
      if(String(from)===String(to))return;
      const post=shadow.save();
      const cell=addr=>Object.values(post.sites).find(c=>c.x===addr[0]&&c.y===addr[1]);
      const a=cell(from).drag,b=cell(to).drag;
      // Reread the same post-write sites with identical incoming activity.
      function read(useOld,noResistance=false){
        // Recreate arrival with the same trapezoid while retaining the written sites.
        const reader=field(g,{...pre,sites:post.sites});
        return reader.step(p,parent,{freeze:true,departure:useOld,noResistance});
      }
      const here=read(false),there=read(true);
      assert.equal(actual.heading,(departure?there:here).heading);
      assert.equal(read(true,true).heading,read(false,true).heading);
      assert.equal(here.interest,there.interest);
      pending={from,to,roll:r,velocity:p.ports.velocity,along:along(p.ports.velocity,r),
        pressureDelta:there.pressure-here.pressure,maxDragGap:Math.max(...sub(a,b).map(Math.abs)),
        turn:gap(here.heading,there.heading),arrival:deg(here.heading),departure:deg(there.heading)};
    }};
    const result=yield* trial(grow,board,seed,'sparkII',192,arena,{cut,
      apply(i,requested,xy,v,p,motor){
        first??=xy;
        const residual=sub(p.ports.velocity,v);
        if(!departure)noise.push(residual);
        else assert(norm(sub(residual,noise[i]))<1e-14);
        if(requested!==motor)changed++;

        const k=xy.map(x=>Math.floor(x/.016)).join(',');
        if(key!==k&&seen.has(k))returns++;
        key=k;seen.add(k);
        if(pending){
          const e=pending;
          e.tick=i;e.trueAlong=along(v,e.roll);e.forward=along(sub(xy,prev),e.roll);
          e.motor=motor;
          if(trace)events.push(e);
          pending=null;
        }
        prev=xy;

      },
      end(xy){last=norm(sub(xy,first));peak=Math.max(last,peak);}
    });
    if(trace){assert.equal(result.trace,trace);assert.deepEqual(result.probe,probe);}
    assert.equal(result.places,seen.size);
    const {stalls,longest,travel,places,escaped,motor,probeError}=result;
    return {writes,stalls,longest,travel,places,returns,last,peak,escaped,motor,changed,probeError};
  }
  // Pause both worlds after sensing and before transport. Either brake
  // inhibits both motors. No signal from the partner enters the field.
  const a=run(false),b=trace?null:run(true);
  let left=a.next(),right=b?.next();
  const veto=[];
  for(let i=0;i<192;i++){
    const {requested,brake}=left.value;
    const motor=brake||right?.value.brake?0:requested;
    if(motor!==requested)veto.push(i);
    left=a.next(motor);
    right=b?.next(motor);
  }
  assert(left.done);
  const arrival=left.value;
  if(trace)return {seed,arena,arrival,events};
  assert(right.done);
  const departure=right.value;
  assert.equal(arrival.motor,departure.motor);
  assert.equal(arrival.writes,departure.writes);
  return {seed,arena,arrival,departure,veto};
}
