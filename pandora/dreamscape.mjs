import assert from 'node:assert/strict';
import {packet,rollInput,landInput,waterInput,changes,rollingMemory,rest} from './dreamscape_health.mjs';
import {starts,together} from './dreamscape_together.mjs';
import {terrainTwin} from './dreamscape_terrain.mjs';
import {createTwin} from '../docs/sphero/twin.mjs';
import {course, createPillbug} from '../docs/pillbug/sim.mjs';
import {grownHead} from '../docs/pillbug/grown.mjs';
import L from '../kraken/lab.cjs';

const floors = ['smooth','mixed','gravel','hills','ramp','stones'];
const rooms = ['still','sand','crosswind','checker','gusts','dusk'];
const {cos,sin,hypot,PI} = Math;

function* life(brain, prior, seed, index, board=null, terrain=false, observe=null, steps=180, telemetry=false, start=null, lesson=null) {
  const before=board?brain.save():null;
  if(board&&prior)assert.deepEqual(before,prior.memory,'rolling memory not restored');
  let tx=prior?.tx??null,effortWrites=0,returns=0,emissions=0;

  const phase = seed * 2.39996323;
  const challenge=lesson?.challenge;
  const room = ({drag:'sand',patches:'checker',crosswind:'crosswind',gusts:'gusts'})[challenge]
    ?? rooms[index % rooms.length];
  if(terrain && !board)throw Error('terrain requires audited packets');
  if(prior && !lesson && Boolean(prior.sample.imu)!==terrain)throw Error('sensor profile changed');
  if(lesson)assert(terrain&&!telemetry&&!start,'independent terrain lesson required');
  const options={seed, parameters:{width:.30,height:.23,observeEvery:20,
    motorTau:.14+.035*(seed%5),rollingDrag:.15+.1*(seed%4),restitution:.15+.1*(seed%6)},
    start:prior?.sample?.position ?? start ?? [.15+.09*cos(phase),.115+.063*sin(phase)],
    velocity:prior?.sample?.velocity};
  const received={messages:0,impacts:0};
  if(prior&&!lesson&&Boolean(prior.sample.telemetry)!==telemetry)throw Error('telemetry profile changed');
  // A new class starts the body at rest. Only the animal's own tissue and clock carry.
  if(lesson){
    options.start=lesson.position.slice();
    options.velocity=[0,0];
  }
  const world=terrain?terrainTwin(options,lesson?null:prior?.sample,{telemetry,...lesson?.surface}):createTwin(options);
  let sample = prior?.sample ?? world.observe(), applied = prior?.applied ?? [0,0];
  if(lesson){sample=world.observe();applied=[0,0];tx=null;}
  let tick = prior?.tick ?? 0, distance=0, stalled=0, error=0, baseline=0, scores=0;
  const cells=new Set();
  for(let k=0;k<steps;k++,tick++){
    const {position:[x,y],velocity,acceleration}=sample;
    const a=phase+k/10;
    // A lamp retraces the first half of its path. Only light reaches the animal.
    const lampPhase=challenge==='reversal'&&k>=90?phase+(178-k)/10:a;
    const dark=challenge==='blackout'&&k>=60&&k<120;
    const light=dark?0:room==='dusk'? 5+500*Math.exp(-300*((x-.15-.1*cos(lampPhase))**2+(y-.115)**2)):35;
    const input=board?packet(sample,tick/10,light,applied,world.config.radius,tx):
      {t:tick/10,velocity,light,ports:{velocity,acceleration,speed:[hypot(...velocity)],applied_roll:applied}};
    if(telemetry){
      const peer=yield (start?{tx,p:sample.position}:tx);
      if(peer){
        if(peer[0]!==null){
          input.ports.message=[peer[0]];
          received.messages++;
        }else received.ambiguous=(received.ambiguous??0)+1;
        input.ports.ir=peer.slice(1);
      }
      if(input.ports.collision)received.impacts++;
    }
    if(board)rollInput(input,board);
    const intent=brain.sense(input);
    if(board){
      assert.equal(intent.memory?.length,board.body.ports.ring_memory.scale.length,'ring read');
      assert(intent.memory.every(Number.isFinite),'invalid ring read');
      if(intent.dose>0)effortWrites++;
      returns+=intent.wakes?.length??0;
      if(board.voice){
        const [byte,...bits]=intent.actions.ir;
        tx=bits.some(Boolean)?[byte>>5,...bits]:null;
        if(tx)emissions++;
      }
    }
    if(intent.aster?.error!=null){
      error+=intent.aster.error;
      baseline+=intent.aster.baseline;
      scores++;
    }
    const speed=Math.min(20,Math.round(intent.speed*936))/936;
    const heading=Math.round(intent.heading*180/PI)*PI/180;
    applied=[speed*cos(heading),speed*sin(heading)];
    const surfaceDrag=room==='sand'?4:room==='checker'&&sin(60*x)*cos(60*y)>0?6:0;
    const surfaceAcceleration=challenge==='pressure'&&k<60?[-.22,0]:
      room==='crosswind'?[.08*cos(a),.08*sin(a)]:
      room==='gusts'&&sin(2*a)>.55?[.22*cos(phase),.22*sin(phase)]:[0,0];
    const contacts=terrain?world.metrics.contacts:world.contactCount("wall");
    const move=[{speed,heading},{surfaceDrag,surfaceAcceleration},20];
    sample=start?yield* world.advance(...move,true):world.interval(...move);
    const [u,v]=sample.position;
    const d=hypot(u-x,v-y);
    if(observe)observe({input,intent,speed,heading,position:[u,v],d,
      ...(challenge?{surfaceDrag,surfaceAcceleration,lampPhase}:{}),
      contact:(terrain?world.metrics.contacts:world.contactCount("wall"))>contacts});
    distance+=d;
    if(speed && d<.001)stalled++;
    cells.add(Math.floor(u/.04)+','+Math.floor(v/.04));
  }
  let memory=brain.save();
  let audit;
  if(board&&steps===180){
    audit={samples:180,effortWrites,returns,emissions,
      ...rollingMemory(board,before,memory,tick)};
    if(telemetry)audit.telemetry={...received,volts:sample.telemetry.voltage[0]};
    if(terrain)audit.terrain=world.metrics;
    if(board.sleep){
      const ids=brain.dream('cycle'), after=brain.save();
      assert.equal(ids.length,board.sleep.budget);
      assert.equal(new Set(ids).size,ids.length);
      assert.equal(after.sleep.rests,memory.sleep.rests+1);
      assert.equal(after.sleep.events.length,0);
      assert.equal(after.sleep.ticks,tick);
      const {even,odd}=after.aster;
      assert.deepEqual(after,{...memory,sleep:after.sleep,aster:{...memory.aster,even,odd}});
      const changed=even.some((row,i)=>row.some((v,j)=>v!==memory.aster.even[i][j]||
        odd[i][j]!==memory.aster.odd[i][j]));
      const split=Math.ceil(ids.length/2);
      audit.cycle={deep:ids.slice(0,split),rem:ids.slice(split),rests:after.sleep.rests,changed};
      memory=after;
    }
    if(board.delay){
      const slept=rest(brain,memory);
      memory=slept.after;
      audit.rest=slept.stats;
    }
  }
  if(memory.aster && memory.aster.writes!==tick-1)throw Error('missing Aster writes');
  return {state:{memory,sample,applied,tick,...(board?.voice?{tx}:{})}, stats:{...(audit?{audit}:{}),room,distance,stalled,cells:cells.size,
    writes:memory.aster?.writes,forecast:scores?Math.sqrt(error/scores):null,
    baseline:scores?Math.sqrt(baseline/scores):null}};
}

export function roll(...args){
  const result=life(...args).next();
  assert(result.done,'telemetry requires synchronized rounds');
  return result.value;
}

function land(memory,seed,index,density,monitor){
  const room=floors[index%6], brain=grownHead({memory:memory??null});
  const before=brain.memory();
  if(memory)assert.deepEqual(before,memory,'pillbug memory not restored');
  let samples=0,touches=0;
  const step=brain.step;
  brain.step=(s,b)=>{
    landInput(s,b);
    samples++;
    if(Math.max(...s.whiskers)>.08)touches++;
    return step(s,b);
  };
  const bug=createPillbug({world:course(room,seed),seed:1,density,rollCost:'motor',legClimb:true,brain});
  let s=bug.snapshot();
  while(s.arrivedAt===null && s.time<90){bug.step();s=bug.snapshot();}
  const state=brain.memory();
  assert(samples>0);
  const {lessons,grew,stalls,rolls}=brain.report();
  const audit={samples,touches,lessons,grew,stalls,rolls,
    changed:changes(before,state,['cost.walk','cost.roll','cells','switchCost','entries','usual'])};
  return {state,stats:{room,arrival:s.arrivedAt,energy:s.energy,...(monitor?{audit}:{})}};
}

export function round(grow,{boards,states,index,seed,legacy=false,terrain=false,telemetry=false}){
  const next={},stats={};
  function keep(id,{state,stats:row}){
    if(!state)throw Error('missing checkpoint '+id);
    next[id]=state;
    stats[id]=row;
  }
  if(boards.lumen_third){
    const ids=['lumen','lumen_peer','lumen_third'];
    assert(terrain&&telemetry&&!legacy&&Object.keys(boards).length===3);
    const lives=ids.map((id,i)=>{
      if(index>0)assert(states[id]?.memory);
      return life(grow(id,boards[id],states[id]?.memory),states[id],seed,index,
        boards[id],true,null,180,true,starts[i]);
    });
    together(lives,(i,row)=>keep(ids[i],row));
    return {states:next,stats};
  }
  const lives={};
  if(telemetry)assert(terrain&&!legacy&&boards.lumen?.voice&&boards.lumen_peer?.voice);
  for(const [id,board] of Object.entries(boards)){
    if(index>0&&!states[id]?.memory)throw Error('missing rolling memory '+id);
    if(board.sleep&&states[id]&&!Object.hasOwn(states[id].memory,'sleep')){
      // Upgrade a pre-cycle room at a complete checkpoint without inventing past episodes.
      const prior=states[id];
      states={...states,[id]:{...prior,memory:{...prior.memory,
        sleep:{events:[],ticks:prior.tick,rests:0}}}};
    }
    const brain=grow(id,board,states[id]?.memory);
    if(!telemetry)keep(id,roll(brain,states[id],seed,index,legacy?null:board,terrain));
    else lives[id]=life(brain,states[id],id==='lumen_peer'?seed+17:seed,index,board,true,null,180,true);
  }
  if(telemetry){
    // Snapshot the previous sends before advancing any guest. Lumen broadcasts
    // to the other boxes. Its own receiver is linked only to the second Lumen.
    let rows=Object.entries(lives).map(([id,it])=>[id,it.next()]);
    for(let i=0;i<180;i++){
      const tx=Object.fromEntries(rows.map(([id,r])=>[id,r.value]));
      rows=rows.map(([id])=>[id,lives[id].next(id==='lumen'?tx.lumen_peer:tx.lumen)]);
    }
    for(const [id,r] of rows){
      assert(r.done);
      keep(id,r.value);
    }
  }
  if(!boards.aster){
    return {states:next,stats};
  }
  for(const density of [8,32]){
    const id='pillbug'+density;
    if(index>0&&!states[id])throw Error('missing pillbug memory '+id);
    keep(id,land(states[id],seed,index,density,!legacy));
  }
  for(const axis of ['plain','mirrored']){
    const id='kraken-'+axis;
    const [body,brain]=L.make({axis,belief:states[id]??null});
    if(index>0&&!states[id])throw Error('missing kraken memory '+id);
    if(states[id])assert.deepEqual(brain.memory().belief,states[id]);
    let samples=0,contacts=0,held=0,curls=0;
    const step=brain.step.bind(brain);
    brain.step=s=>{
      waterInput(s,body.plan.arms,L.K.KC.NEYE);
      samples++;
      if(s.skin.some(a=>a.some(Boolean)))contacts++;
      if(s.held.some(Boolean))held++;
      const command=step(s);
      if(brain.curl.some(a=>a.some(Boolean)))curls++;
      return command;
    };
    const {eaten,grabs,dist}=L.K.day(body,brain,seed,{secs:18});
    const state=brain.memory().belief;
    assert(samples&&state?.size>0&&Math.abs(state.sign)===1&&Number.isFinite(brain.gain),'invalid funnel calibration');
    if(states[id])assert.deepEqual(state,states[id]);
    const audit={samples,contacts,held,curls,calibration:states[id]?'retained':'learned',gain:brain.gain};
    keep(id,{state,stats:{room:axis,eaten,grabs,dist,...(legacy?{}:{audit})}});
  }
  return {states:next,stats};
}
