/* Reference experiment for a factual place register and an independent requester. */
(function (root) {
  'use strict';
  const { RollingBall, arena, floors, dt } = typeof module !== 'undefined' ? require('./twin.js') : root.BoltTwin;
  const entrance = 0.94;
  const laneCount = 6;
  const rise = 0.32;
  const horizonTicks = Math.round(rise / dt);
  const sensingTick = horizonTicks / 2;
  const memoryWeight = 0.10;
  const layouts = [
    ['nominal', 'slick', 'nominal', 'slick', 'slick', 'nominal'],
    ['slick', 'nominal', 'slick', 'nominal', 'nominal', 'slick'],
    ['nominal', 'slick', 'slick', 'nominal', 'slick', 'nominal'],
  ];

  class PlaceRegister {
    constructor() {
      this.records = new Map();
    }

    read(key) {
      const record = this.records.get(key);
      if (!record) return null;
      const { count, mean, recent, lastVisit } = record;
      return {
        count, mean, recentCount: recent.length,
        recentMean: recent.reduce((sum, value) => sum + value, 0) / recent.length,
        lastVisit,
      };
    }

    write(key, distance, visit) {
      const record = this.records.get(key) ?? { count: 0, mean: 0, recent: [], lastVisit: -1 };
      record.count++;
      record.mean += (distance - record.mean) / record.count;
      record.recent.push(distance);
      if (record.recent.length > 3) record.recent.shift();
      record.lastVisit = visit;
      this.records.set(key, record);
    }
  }

  function prepareBall(lane) {
    const body = new RollingBall(floors.nominal);
    body.pos = [0.48, (lane + 0.5) * arena.height / laneCount];
    body.th = 0;
    return body;
  }

  function approachingPlace(body) {
    const [x, y] = body.pos;
    if (x + 2 * dt * body.velocity[0] < entrance) return null;
    return Math.floor(y / arena.height * laneCount);
  }

  function predictDistance(body, key, read, mode) {
    const reference = body.copy();
    const start = reference.pos[0];
    for (let tick = 0; tick < horizonTicks; tick++) reference.step(180, 180);
    const nominal = reference.pos[0] - start;
    // The projected crossing initiates the query. The register returns both histories.
    const asked = mode === 'none' ? null : mode === 'swap' && key < 4 ? key ^ 1 : key;
    const found = asked === null ? null : read(asked);
    const predicted = found ? mode === 'all' ? found.mean : found.recentMean : nominal;
    return { asked, found, nominal, predicted, nominalEnd: reference.pos };
  }

  function visitPlace(memory, { lane, floor, visit, mode = 'recent', measurementError = 0 }) {
    const body = prepareBall(lane);
    let place = approachingPlace(body);
    while (place === null) {
      body.step(74, 74);
      place = approachingPlace(body);
    }
    const origin = body.pos;
    const forecast = predictDistance(body, place, key => memory.read(key), mode);
    const path = [origin];
    let sensed;
    for (let tick = 0; tick < horizonTicks; tick++) {
      body.floor = body.pos[0] >= entrance ? floors[floor] : floors.nominal;
      body.step(180, 180);
      path.push(body.pos);
      if (tick + 1 === sensingTick) {
        sensed = { elapsed: sensingTick * dt, travel: body.pos[0] - origin[0], velocity: body.velocity[0] };
      }
    }
    // Both predictions start at the sensed position. Only the unknown
    // remaining displacement is integrated with the older observation.
    const sensedRemaining = sensed.velocity * (rise - sensed.elapsed);
    const rememberedRemaining = Math.max(0, forecast.predicted - sensed.travel);
    const integrate = weight => sensed.travel + sensedRemaining * (1 - weight) + rememberedRemaining * weight;
    const revised = {
      senseOnly: integrate(0),
      equal: integrate(forecast.found ? 0.5 : 0),
      weak: integrate(forecast.found ? memoryWeight : 0),
    };
    const actual = body.pos[0] - origin[0];
    const measured = actual + measurementError;
    // Only the observer writes, after the measurement window closes.
    memory.write(place, measured, visit);
    return {
      lane, floor, visit, mode, place, origin, path, ...forecast, sensed, revised, actual, measured,
      error: Math.abs(forecast.predicted - actual), after: memory.read(place),
    };
  }

  const api = { PlaceRegister, visitPlace, layouts, laneCount, entrance, horizonSeconds: rise };
  if (typeof module !== 'undefined') module.exports = api;
  else root.BoltPlaceMemory = api;
})(typeof window !== 'undefined' ? window : globalThis);
