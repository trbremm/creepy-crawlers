// Two successive pulses through the same lattice. A bell starts a damped
// packet from rest. Slow contact efficacy persists between packets.
import {tissue} from './voice.mjs';

export function develop(board, saved) {
  const {gene:g, tissue:mesh, contacts} = board;
  const n = contacts.length;
  const version = g.format==="cajal-v5" ? 5 : g.format==="cajal-v2" ? 2 : 1;
  const state = saved ? structuredClone(saved) : {
    version, seed:g.seed, rng:g.seed, rounds:0, probe:[], report:[], pending:null
  };
  function random() {
    state.rng = (Math.imul(1664525, state.rng) + 1013904223) >>> 0;
    return state.rng / 4294967296;
  }
  if (!saved) {
    for (const bank of [state.probe, state.report])
      for (let i=0; i<n; i++) bank.push(g.initial*(2*random()-1));
  }
  if (state.version!==version || state.seed!==g.seed ||
      ![state.probe,state.report].every(bank=>Array.isArray(bank) && bank.length===n &&
        bank.every(v=>Number.isFinite(v) && Math.abs(v)<=4)) ||
      !Number.isInteger(state.rng) || state.rng<0 || state.rng>4294967295 ||
      !Number.isSafeInteger(state.rounds) || state.rounds<0 || state.pending!==null)
    throw Error('bad Cajal checkpoint');

  function pulse(bank, voltage, cut) {
    const packet = tissue(mesh).save();
    for (const c of contacts){
      const signal=Array.isArray(voltage)
        ? c.mix[0]*voltage[0]+c.mix[1]*voltage[1]
        : c.normal*voltage;
      packet.v[c.ear] = (cut.drive ? 0 : g.drive) + g.receptor_gain*signal;
    }
    const wave = tissue({...mesh, substeps:g.clock}, packet);
    wave.step({}, {split:cut.split});
    const arriving = wave.save();
    const local = contacts.map(c=>Math.tanh(g.field_gain*arriving.x[c.site]));
    // Plastic contacts excite the last two layers. Only the distal field
    // reaches the actuator. A lesion here leaves sensation intact.
    const outgoing = tissue(mesh).save();
    contacts.forEach((c,i)=>{outgoing.v[c.site] = cut.motor ? 0 : bank[i]*local[i];});
    const motor = tissue({...mesh, substeps:g.output_ticks}, outgoing);
    motor.step({});
    const end = motor.save();
    const loads = contacts.map(c=>c.normal*end.x[c.exit]);
    const potential = g.output_gain*loads.reduce((a,b)=>a+b,0)/n;
    const probability = 1/(1+Math.exp(-2*potential));
    const choice = Number(random() < probability);
    const trace = contacts.map((c,i)=>c.normal*local[i]*(choice-probability));
    return {choice, probability, local, loads, trace};
  }

  return {
    probe(cut={}) {
      if (state.pending) throw Error('pending observation');
      state.pending = {probe:pulse(state.probe, 0, cut)};
      return state.pending.probe.choice;
    },
    report(voltage, cut={}) {
      const valid=version===5
        ? Array.isArray(voltage)&&voltage.length===2&&voltage.every(Number.isFinite)
        : Number.isFinite(voltage);
      if (!state.pending || state.pending.report || !valid)
        throw Error('invalid observation');
      state.pending.report = pulse(state.report, cut.deaf ? 0 : voltage, cut);
      return state.pending.report.choice;
    },
    finish(reward, cut={}) {
      if (!state.pending?.report || ![-1,0,1].includes(reward)) throw Error('invalid reward');
      const record = state.pending;
      if (!cut.freeze && reward) {
        for (const key of ['probe','report']) {
          const bank = state[key];
          if (key==="probe" && cut.freezeProbe) continue;
          if (key==="probe" && version===2) {
            // Decaying Hebbian trace of the sampled motor command. The same
            // reward modulates both faces, without knowing the socket map.
            const p = record.probe;
            const modulation = g.probe_rate*(reward-g.reward_baseline)*(2*p.choice-1);
            contacts.forEach((c,i)=>{
              const next = g.retention*bank[i]+modulation*c.normal*p.local[i];
              bank[i] = Math.max(-g.probe_limit, Math.min(g.probe_limit,next));
            });
            continue;
          }
          record[key].trace.forEach((e,i)=>{
            bank[i] = Math.max(-4,Math.min(4,bank[i]+g.rate*reward*e));
          });
        }
      }
      state.pending = null;
      state.rounds++;
      return record;
    },
    save() {
      if (state.pending) throw Error('save between specimens');
      return structuredClone(state);
    }
  };
}
