import {pair} from './hemispheres.mjs';
import {tissue} from './voice.mjs';
import {step as pressure} from '../kraken/pressure_only.mjs';

// Offline Compass Cord development. Do not retain open motor, credit,
// elapsed time or peer transactions across bodies or nights.
const options={express:true,rebid:true,offset:true,reverse:true};

function sleep(g,old,fresh,mode){
  const n=g.body.ears.night;
  const cells=fresh.ears.cells;
  let p=old.ears.pressure;
  if(mode==='vent')p=p.map(()=>0);
  const fields=Array.from({length:4},()=>tissue({...g.bridge,ports:[]}));
  const read=n.ports.map(i=>i+75);
  let work=0;
  for(let t=0;t<n.cycles;t++){
    // The local valve gates each directional trace with pressure from
    // the same completed encounter. The middle plane reads the echo.
    p=pressure(n,p,[]);
    const rows=fields.map((field,k)=>{
      if(t===0)n.ports.forEach((site,i)=>field.excite(site,p[80+4*i+k]));
      field.step({});
      return field.displacement(read);
    });
    cells.forEach((cell,i)=>{
      // A neighbouring wave is not permission to overwrite an older trace.
      if(!cell.visits||(!p[5*i+4]&&mode!=='spread'))return;
      const j=mode==='shift'?(i+7)%16:i;
      rows.forEach((row,k)=>{
        const impulse=row[j];
        const gate=Math.tanh(8*Math.abs(impulse))*n.rate;
        const w=cell.conductance[k];
        const change=gate*(p[80+4*i+k]-w);
        work+=Math.abs(change);
        if(mode!=='block')cell.conductance[k]+=change;
      });
    });
  }
  return work;
}

export function lifetime(config,saved){
  const {board:g,practice}=config;
  if(!g.body.ears.night)throw Error('Missing night organ');
  const birth=()=>pair(g,practice,options);
  let live=saved?pair(g,practice,options,saved):birth();
  function night(mode='dream'){
    if(!['dream','vent','shift','block','spread','rest','fresh'].includes(mode))throw Error('Unknown control');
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
  return {step:s=>live.step(s),night,save:()=>live.save()};
}
