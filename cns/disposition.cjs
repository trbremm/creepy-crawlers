// Fixed-input counterfactuals. Node 22. No actuation or online fitting.
'use strict';
const assert = require('node:assert/strict');
const {Pilot} = require('../docs/bolt/echo-pilot.js');
const {Brain, Memory} = require('../docs/bolt/echo.js');
const {rng} = require('../docs/bolt/tapear.js');
const {recognize} = require('../docs/bolt/light-place.js');
const {weights} = require('../docs/bolt/light-place-weights.js');

const tail = process.argv.includes('--tail');
const needs = [1,0];
const pose = {pos:[0,0],velocity:[0,0],th:0,yawRate:0};
const last = 210;
const histories = ['quiet','regular','irregular'];
function fixture(world,seed) {
  const r = rng(world), u = () => r.uniform(-1,1);
  const taps = [60,90,120,150,180,last];
  const shifted = taps.map((t,i)=>i && i<5 ? t+(i%2?1:-1)*(5+Math.floor(r.uniform(0,6))) : t);
  const noise = Array.from({length:last+401},()=>[u()*.009,u()*.009]);
  const angle = Math.PI*u(), axis = [Math.cos(angle),Math.sin(angle)];
  const amplitude = .21+.04*u();
  const survey = Array.from({length:60},(_,i)=>100+32*Math.sin(i*.31)+6*u());
  const known = survey.slice(24,36), novel = known.map(x=>x+120);
  const places = [known,novel].map(q=>recognize(survey,q,weights[seed-1]));
  return {world,seed,noise,axis,amplitude,places,regular:taps,irregular:shifted,quiet:[]};
}

// One local sum, reversing the forecast pin at a seam.
function join(a,b,seams) { return a + (seams%2 ? -b : b); }
function exposure(f,name) {
  const {seed,axis,noise,amplitude} = f;
  const pilot = new Pilot({seed});
  pilot.needs.step = ()=>needs;
  const pulses = [], errors = [], snapshots = {};
  const keys = tail ? ['slow','slowLast','slowEarlier'] :
    ['mirror','slow','cut','straight','slowCut','slowRaw'];
  const arms = keys.map(key=>({
    key, memory:new Memory(seed), brain:new Brain(seed,{history:false})
  }));
  for(let t=0;t<noise.length;t++){
    const tap = f[name].reduce((v,k)=>v+([1,-.25,.1][t-k]??0),0);
    const acc = noise[t].map((v,i)=>v+amplitude*axis[i]*tap);
    const step = pilot.step({tick:t,pose,acc,work:0});
    if(step.pulse) pulses.push(t);
    const a = +step.pulse, b = +pulses.includes(t-30);
    const d = join(a,b,1);
    assert.equal(d+join(b,a,1),0);
    assert.equal(join(a,b,2),join(a,b,0));
    if(d) errors.push([t,d]);
    for(const {key,memory,brain} of arms) {
      // Same frozen occupancy stretcher before clock division. No pulse
      // history or prediction is carried from this adapter into the test.
      // Ablate at the adapter on a known fixture boundary, outside the gates.
      const event = key==='slowLast' ? d && t===last+30 :
        key==='slowEarlier' ? d && t!==last+30 :
        key==='cut' || key==='slowCut' ? false :
        key==='slowRaw' ? a : key==='straight' ? join(a,b,0) : Math.abs(d);
      const [active] = memory.step(event);
      if(key.startsWith('slow') && t%10) continue;
      brain.danger = active;
      brain.step(false,needs);
    }
    const gap = t-last;
    if([100,200,400].includes(gap)) {
      assert(!step.goal && !step.motor && !step.older && !step.recent);
      assert.deepEqual(step.wheels,[0,0]);
      assert(!pilot.brain.memory.line.some(Boolean) && !pilot.brain.queue.some(Boolean));
      snapshots[gap] = Object.fromEntries([['baseline',pilot.brain],...arms.map(x=>[x.key,x.brain])]
        .map(([key,brain])=>[key,capture(brain)]));
    }
  }
  assert.deepEqual(pulses,f[name]);
  return {pulses,errors,snapshots};
}

function capture(brain) {
  return {fields:brain.gates.map(g=>g.h[0].slice()),out:brain.out.slice()};
}
function distance(x,y) {
  return Math.max(...x.fields.flatMap((h,i)=>Array.from(h,(v,j)=>Math.abs(v-y.fields[i][j]))));
}
// Rebuild the receiver on a clean port, transplant only the two recurrent
// fields and their last readouts. Fork independently for every probe.
function probe(seed,state,strength) {
  const brain = new Brain(seed,{history:false,salience:[0,strength]});
  brain.gates.forEach((g,i)=>g.h[0].set(state.fields[i]));
  brain.out = state.out.slice();
  const trace = Array.from({length:6},(_,i)=>brain.step(!i,needs));
  return trace.map(x=>x.motor);
}
function graft(flee,rest) {
  return {fields:[flee.fields[0],rest.fields[1]],out:[flee.out[0],rest.out[1]]};
}
function threshold(seed,state) {
  for(let i=0;i<=100;i++) if(probe(seed,state,i/100).at(-1)<0) return i;
  return null;
}
function run(world,seed) {
  const f = fixture(world,seed);
  const trials = histories.map(name=>exposure(f,name));
  assert(trials[2].errors.length>trials[1].errors.length);
  const strengths = [...f.places.slice().reverse().map(place=>place<0 ? .35 : .1),.9,0];
  const rows = [];
  for(const gap of [100,200,400]) {
    for(const arm of Object.keys(trials[0].snapshots[gap])) {
      const states = trials.map(x=>x.snapshots[gap][arm]);
      const read = state=>strengths.map(s=>probe(seed,state,s).at(-1));
      const scores = states.map(read);
      const delta = states.map(x=>distance(x,states[0]));
      const onset = states.map(x=>threshold(seed,x));
      assert(!onset.includes(null));
      const grafts = [graft(states[2],states[0]),graft(states[0],states[2])];
      const swaps = grafts.map(read);
      if(tail) assert.deepEqual(grafts.map(x=>threshold(seed,x)),[onset[2],onset[0]]);
      assert.deepEqual(swaps,[scores[2],scores[0]]); // rest receives no evidence
      if(arm.endsWith('Cut') || arm==='cut') assert.deepEqual(delta,[0,0,0]);
      rows.push({gap,arm,delta,scores,onset,swaps});
    }
  }
  return {world,seed,places:f.places,histories:trials.map(({pulses,errors})=>({pulses,errors})),rows};
}

const fresh = process.argv.includes('--fresh');
const data = Array.from({length:tail||fresh ? 12 : 3},(_,i)=>[1,2,3].map(seed=>run((tail ? 921 : fresh ? 811 : 401)+i,seed))).flat();
console.log(JSON.stringify(data,null,0).replaceAll('},{"world"', '},\n{"world"'));
