import {develop as parent} from './spark_episodic.mjs';

const pair=v=>Array.isArray(v)&&v.length===2&&v.every(Number.isFinite);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
const zero=n=>Array(n).fill(0);
const valid=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
const dir=h=>[Math.cos(h),Math.sin(h)];
const key=(x,y,n)=>((x%n+n)%n)*n+(y%n+n)%n;

// Finite address bank. An old address outside the current patch is forgotten
// on reuse, never silently identified with a new location.
export function field(g,saved){
  const n=g.directions,axes=zero(n).map((_,i)=>dir(i*2*Math.PI/n));
  const s=saved?structuredClone(saved):{xy:[0,0],time:null,base:null,load:[0,0],
    velocity:[0,0],activity:zero(n),sites:{},ticks:0};
  if(!pair(s.xy)||!pair(s.load)||!pair(s.velocity)||!valid(s.activity,n)||
     !(s.time===null||Number.isFinite(s.time))||!(s.base===null||pair(s.base))||
     !Number.isSafeInteger(s.ticks)||s.ticks<0)throw Error('Invalid inquiry state');
  for(const [k,c] of Object.entries(s.sites)){
    if(!Number.isSafeInteger(c.x)||!Number.isSafeInteger(c.y)||String(key(c.x,c.y,g.side))!==k||
       !pair(c.count)||!pair(c.sum)||!valid(c.drag,n)||!Number.isFinite(c.error)||
       c.count.some(x=>x<0))throw Error('Invalid place');
  }
  function at(x,y,write=false){
    const id=key(x,y,g.side),c=s.sites[id];
    if(c&&c.x===x&&c.y===y)return c;
    if(write)return s.sites[id]={x,y,count:[0,0],sum:[0,0],drag:zero(n),error:0};
  }
  function locate(xy){
    return xy.map(x=>Math.round(x/g.spacing));
  }
  function read(c){
    return [0,1].map(i=>c?.count[i]?c.sum[i]/c.count[i]:0);
  }
  function step(p,o,cut={}){
    const v=p.ports?.velocity,r=p.ports?.applied_roll;
    const dt=s.time===null?0:p.t-s.time;
    const move=pair(v)&&!cut.disconnected&&cut.sensor!=='velocity';
    const drive=move&&pair(r)&&cut.sensor!=='applied_roll';
    const write=!(cut.freeze||cut.noWrite||cut.disconnected);
    const before=locate(s.xy);
    if(move&&dt>0&&dt<=.4)for(let j=0;j<2;j++)s.xy[j]+=dt*(s.velocity[j]+v[j])*.5;
    s.velocity=move?v.slice():[0,0];s.time=p.t;s.ticks++;
    const [x,y]=locate(s.xy),c=at(x,y,write),prior=read(c);
    const z=p.ports?.accelerometer?.[2];
    const raw=[cut.eye||cut.sensor==='light'?null:p.light,
               cut.sensor==='accelerometer'?null:z];
    const gain=s.load.map(l=>cut.flatGain?1:1/(1+l));
    if(!s.base&&write&&raw.every(Number.isFinite))s.base=raw.slice();
    let error=0;
    raw.forEach((value,i)=>{
      if(!s.base||!Number.isFinite(value)||cut.disconnected)return;
      const signal=Math.tanh((value-s.base[i])/g.units[i]);
      error+=gain[i]*(signal-prior[i])**2;
      if(write){
        s.load[i]+=g.calibration*(Math.abs(signal)-s.load[i]);
        c.sum[i]+=signal;c.count[i]++;
      }
    });
    if(write)c.error+=g.adaptation*(error-c.error);
    // Opposed fibres learn how much of delivered effort came back along
    // their own axis. No collision bit, world coordinates or target direction.
    const length=drive?Math.hypot(...r):0;
    if(write&&length>0){
      const source=at(...before,true),old=source.drag.slice();
      axes.forEach((a,i)=>{
        const aligned=Math.max(0,dot(r,a)/length);
        const load=Math.tanh(Math.max(0,aligned-dot(v,a)/length))**4;
        const lateral=(old[(i+n-1)%n]+old[(i+1)%n])/2;
        source.drag[i]=g.decay*old[i]+g.spread*(lateral-old[i])+
          g.adaptation*aligned**2*(load-old[i]);
      });
    }
    const original=dir(o.heading);
    const current=at(x,y);
    let dx=0,dy=0,interest=0,pressure=0;
    const next=axes.map((a,i)=>{
      const near=at(x+Math.round(a[0]),y+Math.round(a[1]));
      const curiosity=cut.noCuriosity?0:
        (g.exploration+(cut.noError?0:g.attraction)*(near?.error??0))/Math.sqrt(1+(near?.count[0]??0));
      const drag=cut.noResistance?0:g.resistance*(current?.drag[i]??0);
      const excitation=dot(original,a)+curiosity-drag;
      const wave=(s.activity[(i+n-1)%n]+s.activity[(i+1)%n])/2;
      const u=g.persistence*wave+(1-g.persistence)*excitation;
      dx+=u*a[0];dy+=u*a[1];interest+=curiosity;pressure+=drag;
      return u;
    });
    s.activity=next;
    const heading=cut.bypass||cut.disconnected||!move||!Math.hypot(dx,dy)?o.heading:Math.atan2(dy,dx);
    return {heading,prior,error,gain,interest:interest/n,pressure:pressure/n,xy:s.xy.slice()};
  }
  return {step,save:()=>structuredClone(s),predict:xy=>read(at(...locate(xy)))};
}

export function develop(board,saved){
  const {inquiry,...base}=saved??{};
  const core=parent(board,saved?base:undefined),map=field(board.inquiry,inquiry);
  return {dream:core.dream,save:()=>({...core.save(),inquiry:map.save()}),
    sense(p,cut={}){
      const o=core.sense(p,cut),trace=map.step(p,o,cut);
      const heading=trace.heading;
      return {...o,heading,actions:{...o.actions,roll:[o.speed,heading]},inquiry:trace};
    }};
}
