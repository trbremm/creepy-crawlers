// Every living voxel has two signed pressure modes and a local energy gate.
// No address knows about the center, community labels, arena or trial scores.
import {step} from '../kraken/pressure_only.mjs';

const norm=([x,y])=>Math.hypot(x,y);
const dot=([x,y],[a,b])=>x*a+y*b;
const delta=([x,y],[a,b])=>[x-a,y-b];
const avg=a=>a.reduce(([x,y],[u,v])=>[x+u/a.length,y+v/a.length],[0,0]);
const edge=(from,gain,gate=-1)=>({from,gain,gate,sensitivity:1});

export function sensors(s){
  const a=s.accelerometer,w=s.gyroscope,r=s.attitude,c=s.command,l=s.light;
  const color=v=>(v??[0,0,0]).slice(0,3).map(u=>u/255);
  return [a.x,a.y,a.z-1,w.x/360,w.y/360,w.z/360,r.yaw/180,r.pitch/90,r.roll/90,
    ...s.velocity,...s.position,c.speed*Math.cos(c.heading),c.speed*Math.sin(c.heading),
    ...color(l.own),...color(l.peer)];
}

export function develop(g,saved,cut={}){
  const n=g.xyz.length,off=new Set(cut.remove);
  const s=structuredClone(saved??{t:0,ids:[],p:Array(n*3).fill(0),
    slow:g.xyz.map(()=>[0,0]),error:Array(n).fill(0),born:{},links:{},events:[]});
  const live=new Set(s.ids);
  function bud(i){
    live.add(i);s.ids.push(i);s.born[i]=s.t;
    const a=cut.sync?0:g.angle[i];
    s.p[3*i]=.18*Math.cos(a);s.p[3*i+1]=.18*Math.sin(a);
    for(const j of g.neighbors[i])if(live.has(j)){
      s.links[i*n+j]=0;s.links[j*n+i]=0;
    }
  }
  if(!saved)[...g.ports,...g.founders].forEach(bud);
  const pair=(i,p=s.p)=>[p[3*i],p[3*i+1]];
  const adjacent=i=>g.neighbors[i].filter(j=>live.has(j)&&!off.has(j));
  // Relax a travel-time field one local hop per tick. The first pressure
  // source to reach a voxel lends it its rhythm. No anatomical regions supplied.
  const source=new Set(g.ports);
  if(g.seam<1&&!saved)s.front=g.xyz.map((_,i)=>source.has(i)?[0,i]:[n,-1]);
  function spread(){
    const next=s.front.slice();
    for(const i of s.ids)if(!source.has(i)&&!off.has(i)){
      let best=[n,-1];
      for(const j of adjacent(i)){
        const [distance,origin]=s.front[j];
        const time=distance+1/(1+.45*s.links[i*n+j]);
        if(time<best[0])best=[time,origin];
      }
      next[i]=best;
    }
    s.front=next;
  }
  const owner=i=>s.front&&s.front[i][1]>=0?s.front[i][1]:i;
  const blank={leak:0,edges:[]};
  function medium(){
    const sites=Array(3*n).fill(blank);
    for(const i of s.ids){
      if(off.has(i))continue;
      const j=3*i,w=cut.sync?g.spin:g.omega[cut.localSpin?i:owner(i)],neighbors=adjacent(i);
      for(const k of [0,1]){
        const a=j+k;
        const edges=[edge(j+1-k,k?w:-w),edge(a,-.135,j+2)];
        let leak=g.leak;
        for(const b of neighbors){
          const permeability=cut.open||owner(i)===owner(b)?1:g.seam;
          const flux=permeability*g.transport*(1+.45*s.links[i*n+b])/6;
          edges.push(edge(3*b+k,flux));leak-=flux;
        }
        sites[a]={leak,edges};
      }
      sites[j+2]={leak:.78,edges:[edge(j,.22,j),edge(j+1,.22,j+1)]};
    }
    return {sites};
  }
  function learn(old){
    for(const i of s.ids){
      const v=pair(i),u=s.slow[i],js=adjacent(i);
      let prediction=[0,0];
      for(const j of js){
        const id=i*n+j,q=pair(j,old),w=s.links[id];
        for(let k=0;k<2;k++)prediction[k]+=w*q[k]/js.length;
        // A local, lagged linear predictor. Credit is limited to this bond.
        if(!cut.freeze)s.links[id]+=g.adapt*(dot(q,delta(v,q.map(a=>w*a)))/
          (.08+dot(q,q))-.03*w);
        s.links[id]=Math.max(-1,Math.min(1,s.links[id]));
      }
      s.error[i]+=g.slow*(norm(delta(v,prediction))-s.error[i]);
      s.slow[i]=u.map((a,k)=>a+g.slow*(v[k]-a));
    }
  }
  // Same interference rule on individual arrivals and the next shell of
  // neighborhoods. A phase cancellation changes growth at equal amplitude.
  function boundary(waves){
    const power=waves.reduce((a,v)=>a+norm(v),0)/waves.length;
    return cut.envelope?power:power-norm(avg(waves));
  }
  function grow(){
    const bids=[];
    for(let i=0;i<n;i++)if(!live.has(i)){
      const js=adjacent(i);
      if(!js.length)continue;
      const fine=boundary(js.map(j=>pair(j)));
      const coarse=boundary(js.map(j=>avg([j,...adjacent(j)].map(k=>s.slow[k]))));
      const unmet=js.reduce((a,j)=>a+s.error[j],0)/js.length;
      const charge=unmet+fine+(cut.single?0:coarse);
      bids.push({i,fine,coarse,unmet,rank:cut.geometry?g.tie[i]:charge+.022*g.tie[i]});
    }
    bids.sort((a,b)=>b.rank-a.rank);
    for(const b of bids.slice(0,Math.min(g.births,g.budget-live.size))){
      bud(b.i);s.events.push([b.i,s.t,b.fine,b.coarse,b.unmet]);
    }
  }
  function advance(sample){
    const old=s.p,forcing=cut.deaf?[]:sensors(sample).map((u,k)=>
      [3*g.ports[k],g.drive*Math.tanh(u)]);
    if(s.front)spread();
    const field=medium();
    for(let k=0;k<g.substeps;k++)s.p=step(field,s.p,k?[]:forcing);
    learn(old);s.t++;
    if(s.t%g.period===0&&live.size<g.budget)grow();
    const [x,y,...lamps]=g.ports.slice(g.inputs.length).map(i=>s.p[3*i]);
    const byte=u=>Math.round(127.5*(1+Math.tanh(2*u)));
    const rgb=lamps.slice(0,6).map(byte);
    const [pixel,contrast,phase]=lamps.slice(6);
    const line=Array.from({length:8},(_,k)=>byte(pixel+contrast*Math.cos(phase+k*Math.PI/4)));
    return {speed:1.275*Math.tanh(Math.hypot(x,y)),heading:Math.atan2(y,x),
      ink:{rgb,line,id:s.t},xy:[x,y],size:live.size};
  }
  return {advance,inspect:()=>s.p.slice(),save:()=>structuredClone(s)};
}
