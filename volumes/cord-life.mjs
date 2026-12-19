import {remember,apertures} from './cord-priority.mjs';
import {pair} from './hemispheres.mjs';
import {tissue} from './voice.mjs';
import {step as pressure} from '../kraken/pressure_only.mjs';

// Offline Compass Cord development. Do not retain open motor, credit,
// elapsed time or peer transactions across bodies or nights.
const options={express:true,rebid:true,offset:true,reverse:true};

function sleep(g,old,fresh,mode,chunk){
  const n=g.body.ears.night;
  const cells=fresh.ears.cells;
  let p=old.ears.pressure;
  const long=chunk&&n.long;
  const prev=chunk?.previous;
  const sheet=long?{sites:n.sites.map((s,i)=>i<80?{...s,leak:long.leak}:s)}:n;
  const before=prev?.before??cells.map(c=>c.conductance.slice());
  if(prev)p=prev.p;
  const gains=n.priority?apertures(n,cells,'sleep'):cells.map(()=>1);
  if(mode==='uniform')gains.fill(1);
  if(mode==='misroute'){
    const active=gains.map((_,i)=>i).filter(i=>p[5*i+4]);
    const values=active.map(i=>gains[i]);
    active.forEach((i,k)=>gains[i]=values[(k+1)%active.length]);
  }
  if(mode==='vent')p=p.map(()=>0);
  const fields=Array.from({length:4},(_,k)=>tissue({...g.bridge,ports:[]},prev?.fields[k]));
  const read=n.ports.map(i=>i+75);
  let work=0,energy=0;
  const start=prev?.tick??0,end=long?start+chunk.steps:n.cycles;
  for(let t=start;t<end;t++){
    // The local valve gates each directional trace with pressure from
    // the same completed encounter. The middle plane reads the echo.
    p=pressure(sheet,p,[]);
    const rows=fields.map((field,k)=>{
      if(long?t%long.period===0:t===0)n.ports.forEach((site,i)=>field.excite(site,gains[i]*p[80+4*i+k]));
      field.step({});
      return field.displacement(read);
    });
    cells.forEach((cell,i)=>{
      // A neighbouring wave is not permission to overwrite an older trace.
      if(!cell.visits||(!p[5*i+4]&&mode!=='spread'))return;
      const j=mode==='shift'?(i+7)%16:i;
      rows.forEach((row,k)=>{
        const impulse=row[j];
        energy+=impulse*impulse;
        const gate=Math.tanh(8*Math.abs(impulse))*n.rate*(long?long.increment:1);
        const w=cell.conductance[k];
        const change=gate*(p[80+4*i+k]-w);
        work+=Math.abs(change);
        if(mode!=='block')cell.conductance[k]+=change;
      });
    });
  }
  if(long){
    chunk.stats={work,energy};
    if(end<long.ticks)return {before,p,tick:end,fields:fields.map(f=>f.save())};
  }
  if(n.priority&&mode!=='block')cells.forEach((cell,i)=>{
    if(p[5*i+4])remember(cell.credit.sleep,before[i],cell.conductance);
  });
  return long?null:work;
}

export function lifetime(config,saved){
  const {board:g,practice}=config;
  if(!g.body.ears.night)throw Error('Missing night organ');
  const birth=()=>pair(g,practice,options);
  let live=saved?pair(g,practice,options,saved):birth();
  let sleeping=saved?.sleeping;
  function dream(steps){
    const long=g.body.ears.night.long;
    const start=sleeping?.[0].tick??0;
    if(!long||!Number.isInteger(steps)||steps<1||start+steps>long.ticks)
      throw Error('Invalid sleep interval');
    const state=live.save(),stats=[];
    sleeping=state.brains.map((b,i)=>{
      const chunk={steps,previous:sleeping?.[i]};
      const progress=sleep(g,b,b,'dream',chunk);
      stats.push(chunk.stats);
      return progress;
    });
    if(!sleeping[0])sleeping=undefined;
    live=pair(g,practice,options,state);
    if(!sleeping)night('rest');
    return stats;
  }
  function night(mode='dream'){
    if(sleeping)throw Error('Still asleep');
    if(!['dream','vent','shift','block','spread','uniform','misroute','rest','fresh'].includes(mode))throw Error('Unknown control');
    const before=live.save(),after=birth().save();
    const work=[];
    if(mode!=='fresh'){
      after.state.gain=before.state.gain;
      after.cord.local.predict=before.cord.local.predict;
      for(const field of ['choice','motor','sense'])
        after.cord[field].load=before.cord[field].load;
      after.brains.forEach((b,i)=>{
        const a=before.brains[i];
        b.ears.cells=a.ears.cells;
        if(a.ears.transfer){
          b.ears.transfer.sites=a.ears.transfer.sites;
          b.ears.transfer.lessons=a.ears.transfer.lessons;
        }
        b.ink.hand=a.ink.hand;
        b.ink.memory.w=a.ink.memory.w;
        b.ink.memory.updates=a.ink.memory.updates;
        b.ink.state.baseline=a.ink.state.baseline;
        b.ink.state.seed=a.ink.state.seed;
        b.impulse.caps.forEach((cap,k)=>cap.gain=a.impulse.caps[k].gain);
        work.push(mode==='rest'?0:sleep(g,a,b,mode));
      });
    }
    live=pair(g,practice,options,after);
    return work;
  }
  return {step(s){
    if(sleeping)throw Error('Still asleep');
    return live.step(s);
  },night,dream,save:()=>sleeping?{...live.save(),sleeping:structuredClone(sleeping)}:live.save()};
}
