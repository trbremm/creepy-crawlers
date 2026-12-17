import {roll} from './dreamscape.mjs';
import {consolidate} from '../volumes/aster_resonance.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const cmd=r=>[Math.min(20,Math.round(r.speed*936)),Math.round(r.heading*180/Math.PI)];
const changes=(a,b)=>a.filter(([v,h],i)=>v!==b[i][0]||h!==b[i][1]).length;
const bytes=x=>Buffer.byteLength(JSON.stringify(x));
const trace=m=>m.resonance??m.survival;

function sleep(grow,id,board,prior){
  const copy=structuredClone(prior),m=copy.memory,s=trace(m);
  const old=bytes(s),pending=hash(s.sleep);
  consolidate(m,board);
  assert.equal(pending,hash(s.sleep));
  assert.equal(s.summary.count+s.sleep.length,m.aster.writes);
  assert.equal(s.evictions??0,0);
  const restarted=grow(id,board,copy.memory);
  assert.equal(hash(restarted.save()),hash(m));
  return {state:copy,stats:{old,bytes:bytes(s),bins:s.summary.rows.length,
    history:s.summary.count,pending:s.sleep.length}};
}

function live(grow,id,board,prior,seed,index,terrain=Boolean(prior.sample.imu)){
  const brain=grow(id,board,prior.memory),packets=[],commands=[];
  const result=roll({
    sense(p){
      packets.push(structuredClone(p));
      const r=brain.sense(p);
      commands.push(cmd(r));
      return r;
    },save:()=>brain.save()
  },prior,seed,index,board,terrain);
  return {...result,packets,commands};
}

export function round(grow,q){
  const {boards,states,seed,index}=q;
  if(q.yin)return yin(grow,q);
  if(q.siblings)return siblings(grow,q);
  const out={states:{},stats:{}};
  for(const [id,board] of Object.entries(boards)){
    const prior=states[id];
    if(q.sleep){
      const r=sleep(grow,id,board,prior);
      out.states[id]=r.state;
      out.stats[id]=r.stats;
      continue;
    }
    const r=live(grow,id,board,prior,seed,index,q.terrain);
    out.states[id]=r.state;
    const row=out.stats[id]={...r.stats,commands:r.commands,digest:hash(r.state)};
    if(q.sleepers){
      row.mismatch={};
      for(const [name,b] of Object.entries(q.sleepers)){
        const brain=grow(name,b,q.copies[name].memory);
        const cmds=r.packets.map(p=>cmd(brain.sense(structuredClone(p))));
        row.mismatch[name]=changes(r.commands,cmds);
      }
    }
  }
  return out;
}

// Matched positions and a single cut of the local deficit-to-tissue write.
function yin(grow,{boards,prior,seed,index}){
  const board=boards.yin;
  // Disable just the write coefficient on a disposable board. Keep the
  // shared effort module byte-identical for existing Yang checkpoints.
  const make=(cut=false)=>grow('yin',cut?{...board,effort:0}:board,structuredClone(prior.memory));
  const result={};
  for(const place of ['wall','centre']){
    const start=structuredClone(prior);
    if(place==='centre')start.sample.position=[.15,.115];
    const packets=[],arms={};
    for(const noEffortWrite of [false,true]){
      const brain=make(noEffortWrite),commands=[];
      let deficit=0,dose=0;
      const r=roll({
        sense(p){
          if(!noEffortWrite)packets.push(structuredClone(p));
          const intent=brain.sense(p);
          if(commands.length>0&&commands.length<=40)deficit+=intent.deficit;
          dose+=intent.dose;
          commands.push(cmd(intent));
          return intent;
        },save:()=>brain.save()
      },start,seed,index,board,Boolean(start.sample.imu));
      const intoCorner=commands.filter(([v,h])=>v>0&&Math.cos(h*Math.PI/180)<-1e-10&&
        Math.sin(h*Math.PI/180)<-1e-10).length;
      arms[noEffortWrite?'cut':'intact']={commands,intoCorner,distance:r.stats.distance,
        stalled:r.stats.stalled,end:r.state.sample.position,deficit:deficit/40,dose};
    }
    const replay=make(true);
    const cut=packets.map(p=>cmd(replay.sense(p)));
    const liveChanges=changes(arms.intact.commands,arms.cut.commands);
    const replayChanges=changes(arms.intact.commands,cut);
    assert.deepEqual(arms.intact.commands[0],arms.cut.commands[0]);
    assert.equal(arms.cut.dose,0);
    delete arms.intact.commands;
    delete arms.cut.commands;
    result[place]={...arms,liveChanges,replayChanges};
    if(place==='wall'){
      // Synthetic speed control on copies. The actual live trajectory is untouched.
      result.probe=[0,1,-1].map(scale=>{
        const packet=structuredClone(packets[0]);
        const v=packet.ports.applied_roll.map(x=>scale*x);
        packet.velocity=packet.ports.velocity=v;
        packet.ports.speed=[Math.hypot(...v)];
        const {deficit,dose}=make().sense(packet);
        return {scale,deficit,dose};
      });
    }
  }
  return result;
}

// Two histories from the same inherited board and starting state.
function siblings(grow,{boards,prior,sleeper}){
  const id='aster_resonance',board=boards[id];
  const lives=[0,4].map((room,i)=>
    live(grow,id,board,structuredClone(prior),202601+i,room).state);
  const copies=lives.map(p=>sleep(grow,id,sleeper,p).state);
  return lives.map((p,i)=>{
    const test=live(grow,id,board,structuredClone(p),202603,1);
    const replay=copies.map(c=>{
      const brain=grow(id,sleeper,structuredClone(c.memory));
      const cmds=test.packets.map(packet=>cmd(brain.sense(structuredClone(packet))));
      return {all:changes(test.commands,cmds),late:changes(test.commands.slice(40),cmds.slice(40))};
    });
    return {source:i?'gusts':'still',packets:hash(test.packets),self:replay[i],other:replay[1-i]};
  });
}
