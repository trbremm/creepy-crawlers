/** A bounded, measured-motion cascade for the spatial tentacle bench. */
import assert from 'node:assert/strict';

export const SPAN = 64;
const LOAD = 2;
const MOTION = 0.001;
const MAX_HOPS = 2;

function graph(mode, seed, width) {
  const size = 4 * width, sites = Array.from({length: size}, (_, i) => i);
  let state = seed + 301;
  if (mode === 'cascade_rewired') for (let i = size - 1; i > 0; i--) {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    const j = state % (i + 1);
    [sites[i], sites[j]] = [sites[j], sites[i]];
  }
  const peers = sites.map(() => []);
  for (let i = 0; i < size - 1; i++) {
    if (i % width === width - 1) continue;
    const a = sites[i], b = sites[i + 1];
    peers[a].push(b);
    peers[b].push(a);
  }
  assert(peers.filter(row => row.length === 2).length === 4 * (width - 2));
  return peers;
}

export function scenes(recorded) {
  const force = recorded.runs[0].observations.map(frame => frame.map(arm => {
    return arm.reduce(([pair, object], site) => [pair + site[1], object + site[2]], [0, 0]);
  }));
  const found = [];
  for (let start = 6; start + SPAN <= force.length; start++) {
    if (found.some(row => start - row.start < 96)) continue;
    const prefix = force.slice(start - 6, start);
    const armForces = prefix.at(-1);
    const pair = armForces.map(([load], arm) => ({arm, load})).filter(({arm, load}) =>
      load >= LOAD && prefix.filter(frame => frame[arm][0] >= LOAD).length >= 5)
      .sort((a, b) => b.load - a.load).slice(0, 2).map(row => row.arm).sort();
    if (pair.length < 2) continue;
    const objectArm = armForces.findIndex(([, load], arm) => !pair.includes(arm) && load >= LOAD &&
      prefix.filter(frame => frame[arm][1] >= LOAD).length >= 4 &&
      prefix.every(frame => frame[arm][0] < LOAD));
    if (objectArm < 0) continue;
    found.push({start, pair, objectArm});
    if (found.length === 2) break;
  }
  return found;
}

export function makeCascade(Spatial, width, seed, mode, scene) {
  const peers = graph(mode, seed, width);
  const assistance = Array(peers.length).fill(null);
  const empty = () => peers.map(() => []);
  let inbox = empty(), outbound = empty(), events = [];
  let tick = 0, target = null;
  let previous = [];
  let prefix = null;

  function send(from, avoid, root, direction, hop, strength) {
    if (hop > MAX_HOPS) return;
    for (const to of peers[from]) {
      if (to !== avoid) outbound[to].push({root, from, direction, hop, strength});
    }
  }

  function recruit(site, sample) {
    const {angle, lever, action, load, previous: stock} = sample;
    const preceding = assistance[site];
    assistance[site] = null;
    const axis = Math.abs(lever) >= 1e-5 ? Math.sign(lever) : 0;
    const sustained = old => old >= LOAD && load >= LOAD && load > 0.65 * old;
    if (sample.relieved) events.push({site, stockRelief: true, load});
    if (preceding) {
      const confirmed = preceding.action * (angle - preceding.angle) >= MOTION;
      events.push({site, root: preceding.root, hop: preceding.hop, confirmed, load});
      if (confirmed && axis && sustained(preceding.load)) {
        send(site, preceding.from, preceding.root, preceding.action * axis, preceding.hop + 1, load);
      }
    }
    if (sample.accepted && !sample.relieved && !sample.limited && axis && sustained(stock.load)) {
      events.push({site, emitted: true, load, action: stock.action});
      send(site, -1, site, stock.action * axis, 1, load);
    }
    const request = inbox[site].slice().sort((a, b) => b.strength - a.strength || a.root - b.root)[0];
    if (!request || !axis || action || sample.limited) return 0;
    const pushed = request.direction * axis;
    assistance[site] = {...request, angle, action: pushed, load};
    events.push({site, ...request, received: true, action: pushed, load});
    return pushed;
  }

  function forces(contacts, selected) {
    let pair = 0, object = 0;
    for (const c of contacts) {
      if (c.arms?.includes(scene.pair[0]) && c.arms.includes(scene.pair[1])) pair += c.force;
      if (c.arm === scene.objectArm && c.ball === selected) object += c.force;
    }
    return {pair, object};
  }

  return {
    spatial: {
      ...Spatial,
      driveDepth(sim, arm, tip, targetY, load, signedLoad) {
        const feedback = mode === 'cascade_stock' || tick < scene.start ? null
          : {recruit: (segment, sample) => recruit(arm.i * width + segment, sample)};
        Spatial.driveDepth(sim, arm, tip, targetY, load, signedLoad, feedback);
      },
    },
    observe(frame, contacts) {
      const t = tick++;
      let record = null;
      if (t < scene.start) {
        if (t >= scene.start - 6) previous.push(contacts);
        if (t === scene.start - 1) {
          const object = contacts.filter(c => c.arm === scene.objectArm).sort((a, b) => b.force - a.force)[0];
          if (object) target = object.ball;
          const refs = previous.map(rows => forces(rows, target));
          prefix = {target, refs, verified: refs.at(-1).pair >= LOAD && refs.at(-1).object >= LOAD};
        }
      } else {
        record = {tick: t, ...forces(contacts, target), events, ...(t === scene.start ? {prefix} : {})};
      }
      events = [];
      inbox = outbound;
      outbound = empty();
      return record;
    },
  };
}

export function scoreCascade(scene, run, width) {
  const frames = run.observations;
  const {refs, verified, target} = frames[0].prefix;
  if (!verified) return {verified, target};
  const reference = refs.reduce((sum, frame) => sum + frame.pair, 0) / refs.length;
  const limit = Math.max(LOAD, reference * 0.35);
  const touched = frames.map(row => row.pair >= limit);
  const events = frames.flatMap(row => row.events.map(event => ({tick: row.tick, ...event})));
  const rooted = events.filter(e => e.received && scene.pair.includes(Math.floor(e.root / width)));
  const objectPulses = events.filter(e => e.received && Math.floor(e.site / width) === scene.objectArm);
  const reliefAt = touched.findIndex((above, i) => !above && touched.slice(i, i + 3).length === 3 &&
    touched.slice(i, i + 3).every(value => !value));
  let quiet = 0, afterRelief = 0, inFlight = 0;
  for (const [i, row] of frames.entries()) {
    quiet = touched[i] ? 0 : quiet + 1;
    const recruited = rooted.filter(e => e.tick === row.tick).length;
    if (quiet > 2) afterRelief += recruited;
    else if (quiet) inFlight += recruited;
  }
  return {
    verified, target, reference, limit,
    pairImpulse: 0.02 * frames.reduce((sum, row) => sum + row.pair, 0),
    relief: reliefAt < 0 ? null : reliefAt,
    clearTicks: touched.filter(value => !value).length,
    rooted: rooted.length, secondHop: rooted.filter(e => e.hop === 2).length,
    afterRelief, inFlight,
    objectPulses: objectPulses.length,
    objectTicks: frames.slice(0, 20).filter(row => row.object >= LOAD).length,
    objectImpulse: 0.02 * frames.slice(0, 20).reduce((sum, row) => sum + row.object, 0),
  };
}
