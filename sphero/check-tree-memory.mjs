/** Two recalled outcomes interfere at a directional arena. No motor port has a branch ID. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { pathToFileURL } from 'node:url';
import plant from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motorModel from '../docs/bolt/motor-volume.js';
import weights from '../docs/bolt/motor-volume-weights.js';

const { RollingBall, floors, dt } = plant;
const forkWeights = JSON.parse(readFileSync(new URL('../ribbon/tree/results/router_school_20261211.json', import.meta.url))).weights;
const floorNames = ['nominal', 'slick'];
const drive = 160, cueTick = 14, price = 0.35;
const mean = xs => xs.reduce((a,b) => a+b,0)/xs.length;
const sigmoid = x => 1/(1+Math.exp(-x));
const axes = Array.from({length: 12}, (_,i) => [Math.cos(i*Math.PI/6), Math.sin(i*Math.PI/6)]);

function episode(floor, seed, power) {
  const b = new RollingBall(floors[floor]), rig = new sensors.SensorRig({seed,noisy:true});
  b.th = 0; b.pos = [0.55,0.75];
  for (let tick = 0; tick < 30; tick++) {
    const packet = rig.capture(b).find(p => p.sensor === 'accelerometer' && p.tick === cueTick);
    if (packet) return {body:b, cue:packet.values.y * 9.80665, delivery:tick};
    b.step(power,power);
  }
  throw Error('Missing fixture packet');
}

function measure(b, commands) {
  const clone = b.copy();
  for (const pair of commands) clone.step(...pair);
  const travel = clone.pos[0]-b.pos[0], effort = clone.effort-b.effort;
  return { travel, effort, utility:travel-price*effort, wall:clone.hitWall };
}

function acquire(seed) {
  return floorNames.map((floor,i) => {
    const {body,cue} = episode(floor,seed+i,drive);
    const stroke = power => measure(body,Array(20).fill([power,power]));
    const onward = stroke(drive), coast = stroke(0);
    return {cue,onward,coast,outcome:onward.utility-coast.utility};
  });
}

// Full-reach depth-one layout from ribbon/tree/geom.py: both child centers are
// tanh(ell/2) from the origin. Each emitter sits at its child's center. Use
// the trained distance filter, gate and receiver. Soft cue matches replace
// the downward school's mutually exclusive externally supplied address bits.
export function curvedSockets(seed) {
  const w = forkWeights['hyp:'+seed], r = Math.tanh(0.5);
  const chord = 2*r*Math.sin(0.7);
  const crossDistance = 2*Math.asinh(chord/(1-r*r));
  const links = [0,crossDistance].map(d => sigmoid(32*(w.radius-d)));
  return match => {
    const emit = match.map(m => sigmoid(w.gate[0]+w.gate[1]+w.gate[2]*m));
    return emit.map((e,i) => sigmoid(w.read_bias+w.read_gain*(e*links[0]+emit[1-i]*links[1])));
  };
}

export function fork(seed) {
  const sockets = curvedSockets(seed);
  return (records,cue) => sockets(records.map(record =>
    cue === null ? 0.5 : Math.exp(-0.5*((cue-record.cue)/0.35)**2)));
}

export { acquire, episode, response };

function arena(activity,outcomes,enabled) {
  const contributions = outcomes.map((v,i) => enabled[i] ? activity[i]*v*8 : 0);
  // A fixed forward beacon and two independent signed writes to the same ring.
  const cells = axes.map(([x]) => 0.12*x + contributions[0]*x + contributions[1]*x);
  const goal = [0,1].map(k => 2*mean(cells.map((v,i) => v*axes[i][k])));
  return {contributions,goal};
}

function response(model,body,stages,outcomes,enabled=[true,true]) {
  const motor = new motorModel.MotorVolume(model,{delay:[60,40]});
  const pose = {pos:[0,0],th:0,velocity:body.velocity.slice(),yawRate:0};
  let previous = [drive,drive];
  const commands = [];
  for (const stage of stages) {
    const {goal} = arena(stage.activity,stage.outcomes ?? outcomes,stage.enabled ?? enabled);
    for (let tick=0;tick<stage.ticks;tick++) {
      previous = motor.step(pose,goal,previous);
      commands.push(previous);
    }
  }
  return {power:previous,commands};
}

function distance(a,b) { return Math.hypot(a[0]-b[0],a[1]-b[1]); }

function compare(routerSeed,model,records,floor,id,reversed) {
  const route = fork(routerSeed);
  const memories = reversed ? records.slice().reverse() : records;
  const outcomes = memories.map(r => r.outcome), swapped = outcomes.slice().reverse();
  const power = drive + (id%5-2)*4;
  const noise = 100000+id*173+routerSeed*1901;
  const {body,cue,delivery} = episode(floor,noise,power);
  const other = episode(floorNames.find(name => name!==floor),noise,power);
  const ambiguous = route(memories,null), fresh = route(memories,cue), contrary = route(memories,other.cue);
  // The four ambiguous ticks ALWAYS use the same intact memories before
  // intervention. Replay that prefix so every fork has identical motor state.
  const prefix = {activity:ambiguous,ticks:4,outcomes,enabled:[true,true]};
  const post = {activity:fresh,ticks:8};
  const read = (o,on) => response(model,body,[prefix,post],o,on);
  const winner = fresh[0]>=fresh[1] ? 0 : 1;
  const normal = read(outcomes), exchange = read(swapped);
  assert.deepEqual(normal.commands.slice(0,4),exchange.commands.slice(0,4));
  const ref = outcomes.map(v => read([v,v]).power);
  const followDistance = distance(exchange.power,ref[1-winner]);
  const branchDistance = distance(exchange.power,ref[winner]);
  const classification = followDistance === branchDistance ? 'tie' :
    followDistance < branchDistance ? 'memory' : 'branch';
  const after = response(model,body,[prefix,post,{activity:contrary,ticks:8}],outcomes);
  const intactAfter = response(model,body,[prefix,post,{activity:fresh,ticks:8}],outcomes);
  const physical = result => measure(body,[[power,power],[power,power],...result.commands.slice(4)]);
  const silent = read(outcomes,[false,false]);
  return {routerSeed,motorSeed:model.seed,id,floor,reversed,cue,delivery,ambiguous,fresh,contrary,winner,
    correctBranch:(reversed ? 1-winner : winner)===floorNames.indexOf(floor),
    ambiguousArena:arena(ambiguous,outcomes,[true,true]), arena:arena(fresh,outcomes,[true,true]),
    swappedArena:arena(fresh,swapped,[true,true]), reference:ref,normal:normal.power,swapped:exchange.power,
    classification,followDistance,branchDistance,
    silenceLeft:read(outcomes,[false,true]).power,silenceRight:read(outcomes,[true,false]).power,silent:silent.power,
    reversal:{power:after.power,continued:intactAfter.power,winnerChanged:(contrary[0]>=contrary[1]?0:1)!==winner},
    physical:{normal:physical(normal),swapped:physical(exchange),silent:physical(silent)}};
}

export function bench() {
  const rows=[],writes=[];
  for(const seed of [1,2,3]) {
    const records=acquire(1200+seed*79);
    writes.push({seed,records});
    for(const model of weights.filter(w=>w.recurrent && w.relief)) for(const floor of floorNames) {
      for(let id=0;id<12;id++) {
        const a=compare(seed,model,records,floor,id,false), b=compare(seed,model,records,floor,id,true);
        assert.deepEqual(a.normal,b.normal);
        assert.deepEqual(a.swapped,b.swapped);
        rows.push(a,b);
      }
    }
  }
  const groups=[];
  for(const seed of [11,29,47]) for(const floor of floorNames) {
    const rs=rows.filter(r=>r.motorSeed===seed && r.floor===floor);
    groups.push({seed,floor,n:rs.length,memory:rs.filter(r=>r.classification==='memory').length,
      branch:rs.filter(r=>r.classification==='branch').length,tie:rs.filter(r=>r.classification==='tie').length,
      correct:rs.filter(r=>r.correctBranch).length,changed:rs.filter(r=>distance(r.normal,r.swapped)>0).length,
      reversalChanged:rs.filter(r=>distance(r.reversal.power,r.reversal.continued)>0).length,
      motionMm:Object.fromEntries(['normal','swapped','silent'].map(k=>[k,1000*mean(rs.map(r=>r.physical[k].travel))])),
      utilityMm:Object.fromEntries(['normal','swapped','silent'].map(k=>[k,1000*mean(rs.map(r=>r.physical[k].utility))]))});
  }
  return {writes,groups,rows};
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const result=bench();
  if(process.argv[2]) writeFileSync(process.argv[2],gzipSync(JSON.stringify(result)),{flag:'wx'});
  console.log(JSON.stringify({writes:result.writes,groups:result.groups},null,2));
}
