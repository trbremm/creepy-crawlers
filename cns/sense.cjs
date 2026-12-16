'use strict';
// A one-axis synthetic roll. All accelerations are g, angles radians, time ticks 20 ms.
const {RollingBall, dt} = require('../docs/bolt/twin.js');
const assert = require('node:assert/strict');
const arms = ['raw', 'aligned', 'predicted'];
const strikes = [[36,.30,0],[59,.25,Math.PI],[80,.17,Math.PI/3],[108,.15,-Math.PI/2]];
const rotate = ([f,z], p) => [f*Math.cos(p)-z*Math.sin(p), f*Math.sin(p)+z*Math.cos(p)];

function advance(ball, command) {
  const before = ball.velocity[0];
  ball.step(command, command);
  assert(!ball.hitWall);
  return (ball.velocity[0]-before)/(dt*9.81);
}

function replay(seed, pose, sign, strike, tapped) {
  const id = [seed,pose,sign,strike,tapped?'tap':'quiet'].join('/');
  const [tick,amplitude,angle] = strikes[strike];
  const tapTick = tapped ? tick : null;
  let state = seed*997 + strike*53;
  function noise() {
    state = (Math.imul(1664525,state)+1013904223) >>> 0;
    return state/2**31-1;
  }
  const body = new RollingBall(), estimate = new RollingBall();
  body.th = estimate.th = 0;
  const rest = rotate([0,1],pose);
  const row = {id,tapTick,raw:[],aligned:[],predicted:[]};
  let pitch = pose, attitude = pose;
  const above = {};
  for (let t=0; t<150; ++t) {
    const command = sign*(t<25?0:t<55?205:t<89?-220:t<115?170:0);
    const a = advance(body,command);
    // Open loop efference copy. Same nominal floor but underestimate drive by 12%.
    const expected = advance(estimate,.88*command);
    // Synthetic rocking and a lagged, noisy attitude sensor.
    pitch += .24*(pose + .93*a - pitch);
    attitude += .65*(pitch-attitude);
    const observed = attitude+.008*noise();
    const impulse = tapped ? amplitude*([1,-.25,.1][t-tick] ?? 0) : 0;
    const sensor = rotate([a+impulse*Math.cos(angle),1+impulse*Math.sin(angle)],pitch)
      .map(x=>x+.009*noise());
    const [f,z] = rotate(sensor,-observed);
    const residual = {
      raw: Math.hypot(sensor[0]-rest[0],sensor[1]-rest[1]),
      aligned: Math.hypot(f,z-1),
      predicted: Math.hypot(f-expected,z-1)
    };
    for (const arm of arms) {
      const active = residual[arm]>.14;
      row[arm].push(Number(active && !above[arm]));
      above[arm] = active;
    }
  }
  return row;
}

function cases() {
  const rows = [];
  for (const seed of [11,29,47]) for (const pose of [-.8,0,.8])
    for (const sign of [-1,1]) for (const strike of strikes.keys())
      for (const tapped of [false,true]) rows.push(replay(seed,pose,sign,strike,tapped));
  return rows;
}

function score(rows,arm) {
  const missed=[], latency=[0,0,0];
  let quietFalse=0, tapFalse=0, distinct=0, firstFailure=null;
  for (const [i,row] of rows.entries()) {
    const events = row[arm].flatMap((v,t)=>v?[t]:[]);
    const tick = row.tapTick;
    const timely = t=>tick!==null && t>=tick && t<=tick+2;
    const hit = events.find(timely);
    const extra = events.length - Number(hit!==undefined);
    if (tick===null) quietFalse+=extra;
    else {
      tapFalse+=extra;
      if (hit===undefined) missed.push(row.id);
      else {
        latency[hit-tick]++;
        if (!rows[i-1][arm].some((v,t)=>v && timely(t))) distinct++;
      }
    }
    if (extra || (tick!==null && hit===undefined)) firstFailure ??= {id:row.id,tapTick:tick,events};
  }
  return {hits:latency.reduce((x,y)=>x+y),distinct,latency,quietFalse,tapFalse,
          falseOnsets:quietFalse+tapFalse,firstFailure,missed};
}

module.exports = {cases,score};
if (require.main===module) {
  const rows = cases();
  const scores = Object.fromEntries(arms.map(arm=>[arm,score(rows,arm)]));
  let selected = 'raw';
  for (const arm of arms.slice(1)) {
    const prev = scores[selected], next = scores[arm];
    if (next.falseOnsets<prev.falseOnsets && next.missed.every(id=>prev.missed.includes(id))) selected=arm;
  }
  const report = {hz:1/dt,pairs:rows.length/2,scores,selected};
  require('node:fs').writeFileSync(require('node:path').join(__dirname,'sense.json'),JSON.stringify(report,null,2)+'\n');
  console.log(report);
}
