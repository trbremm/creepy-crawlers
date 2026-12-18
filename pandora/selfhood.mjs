// The world and scorer are outside both live organs. No onset list reaches a reader.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import net from 'node:net';
import {tissue} from '../volumes/voice.mjs';
import {active,reader} from '../volumes/reafference.mjs';
import {develop} from '../volumes/inquiry.mjs';

let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};
const {board,seed,start,ticks,exam}=JSON.parse(readFileSync(0,'utf8'));
const {mesh,g,sites}=board;
const distal=mesh.inputs.map(i=>675+i);
const zeros=()=>Array(8).fill(0);
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const digest=()=>createHash('sha256');
const put=(h,x)=>h.update(Buffer.from(new Float64Array(x).buffer));

function stream(saved,n,gain,mode='active',practice=false,tape=[]){
  const body=tissue({...mesh,ports:[]},saved?.body);
  const brain=active(board,seed,saved?.brain);
  const ear=reader(g,'short',saved?.ear);
  const flex=develop(board,saved?.flex);
  const sensory=digest(),far=digest(),rows=[],moves=[],events=[],negative=[],probes=[],reports=[];
  const passive=mode==='passive'||mode==='rest';
  const ask=['intercept','all','yoked'].includes(mode);
  let next=saved?.next??zeros(),previous=saved?.previous??zeros();
  const schedule=new Map();
  for(const [t,k,v] of tape){
    if(!schedule.has(t))schedule.set(t,zeros());
    schedule.get(t)[k]=v;
  }
  for(let t=0;t<n;t++){
    const motor=passive?zeros():brain.step(body.displacement(sites));
    const probe=mode==='yoked'?schedule.get(t)??zeros():ask?next:zeros();
    const cmd=motor.map((v,k)=>v+probe[k]);
    const impulse=zeros(),external=mode==='passive'?(schedule.get(t)??zeros()):zeros();
    for(let k=0;k<8;k++){
      if(motor[k])moves.push([t,k,motor[k]]);
      if(probe[k])probes.push([t,k,probe[k]]);
      if(mode==='blocked')continue;
      if(mode==='replace'||mode==='all'||(ask&&Math.abs(cmd[k])>=.5))
        external[k]+=gain*cmd[k];
      else impulse[k]=gain*cmd[k];
      if(mode==='extra')external[k]+=.7*motor[k];
    }
    const before=ask?body.save().v:null;
    impulse.forEach((v,k)=>{if(v)body.excite(mesh.inputs[k],v);});
    let pickup;
    if(ask){
      const after=body.save().v;
      pickup=mesh.inputs.map(j=>(after[j]-before[j])*board.gain);
    }
    external.forEach((v,k)=>{if(v)body.excite(mesh.inputs[k],v);});
    body.step({});
    const x=body.displacement(sites),face=body.displacement(distal);
    put(sensory,x);put(far,face);
    const signal=mode==='delay'?previous:cmd;
    const r=ear.step(x,signal,practice);
    previous=cmd;
    for(const k of r.events)events.push([t,k]);
    r.residual.forEach((v,k)=>{if(v < -g.threshold)negative.push([t,k]);});
    if(ask||practice){
      // Isolated practice uses transmitted gain times the unit impulse.
      const y=body.displacement(mesh.inputs).map((v,k)=>
        (ask?pickup[k]:impulse[k]*board.gain)+board.sync.mount*v);
      const a=flex.step(x,y,cmd,practice);
      next=a.motorOut;
      for(const k of a.reports)reports.push([t,k]);
    }
    if(!practice && mode==='active' && rows.length<3 && (cmd.some(Boolean)||r.events.length))
      rows.push({t,cmd,x,face,residual:r.residual});
  }
  const end={body:body.save(),brain:brain.save(),ear:ear.save(),flex:flex.save(),previous,next};
  const trace={sensory:sensory.digest('hex'),far:far.digest('hex'),moves,events,negative,probes,reports,rows};
  return {end,trace};
}

function compare(s,gain){
  const n=1152, arms={};
  const activeRun=stream(s,n,gain);
  arms.active=activeRun.trace;
  const replay=arms.active.moves.map(([t,k,v])=>[t,k,v*gain]);
  for(const mode of ['passive','delay','replace','blocked','rest','extra'])
    arms[mode]=stream(s,n,gain,mode,false,replay).trace;
  for(const key of ['sensory','far']){
    for(const name of ['passive','delay','replace'])assert.equal(arms.active[key],arms[name][key]);
    assert.equal(arms.blocked[key],arms.rest[key]);
  }
  for(const key of ['moves','events','negative'])assert.deepEqual(arms.active[key],arms.replace[key]);
  assert.deepEqual(arms.active.moves,arms.delay.moves);
  assert(!s.previous.some(Boolean)&&!activeRun.end.previous.some(Boolean),'copy dose boundary');
  return arms;
}

function finish(s){
  const baseline=compare(s,1);
  const changing=stream(s,3600,2,'active',true);
  // Same body and physical history, but retain the old prediction contacts.
  const trained=changing.end, frozen=structuredClone(trained);
  for(const k of ['w','P'])frozen.ear[k]=s.ear[k];
  const adapted=compare(trained,2), locked=compare(frozen,2);
  assert.equal(locked.active.sensory,adapted.active.sensory);
  const curiosity={};
  for(const mode of ['intercept','all'])curiosity[mode]=stream(s,1152,1,mode).trace;
  const shifted=curiosity.intercept.probes.map(([t,k,v])=>[(t+137)%1152,k,v]);
  curiosity.yoked=stream(s,1152,1,'yoked',false,shifted).trace;
  assert.equal(curiosity.yoked.probes.length,shifted.length);
  return {baseline,adapted,locked,returning:compare(trained,1),curiosity,
    practice:changing.trace,weights:[s.ear.w,trained.ear.w],after:hash(trained)};
}

const learned=stream(start,ticks,1,'active',true);
const out={checkpoint:learned.end,training:learned.trace};
if(exam)out.report=finish(learned.end);
assert.equal(attempts,0);
process.stdout.write(JSON.stringify({...out,attempts}));
