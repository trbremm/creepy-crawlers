// Two independent instances of the exported flight board. Units are metres and seconds.
const fs = require('node:fs');
const path = require('node:path');
const {Fly, Brain, DT, heading, mv} = require('./body.cjs');
const clip = (x, a, b) => Math.min(b, Math.max(a, x));
const dot = (a, b) => a.reduce((sum, x, i) => sum + x * b[i], 0);

function run(makePilot, scene, observeGap) {
  const {gap, angle, yaw, skew, seed, kick, impulse} = scene;
  const offset = [Math.cos(angle) * gap / 2, Math.sin(angle) * gap / 2];
  const bodies = [-1, 1].map(sign => new Fly([sign * offset[0], sign * offset[1], 0.20], yaw + sign * skew));
  const starts = bodies.map(b => b.p.slice());
  const boards = bodies.map(() => new Brain(seed, 'part', '1', false, 'off'));
  const pilots = bodies.map(() => makePilot());
  const trace = [];
  let minimum = Infinity, zError = 0, tilt = 0, good = 0, tailCount = 0, alignment = 0;
  let commands;
  for (let tick = 0; tick < Math.round(2.5 / DT); tick++) {
    if (tick === Math.round(1 / DT)) {
      if (impulse) {
        // Use the live line of centres as the outward axis for the first fly.
        const dx = bodies[0].p[0] - bodies[1].p[0], dy = bodies[0].p[1] - bodies[1].p[1];
        const h = Math.hypot(dx, dy), x = dx / h, y = dy / h;
        bodies[0].v[0] += x * impulse.radial - y * impulse.tangent;
        bodies[0].v[1] += y * impulse.radial + x * impulse.tangent;
      } else {
        bodies[0].v[0] -= Math.sin(yaw) * kick;
        bodies[0].v[1] += Math.cos(yaw) * kick;
      }
    }
    if (tick % 2 === 0) commands = bodies.map((b, i) => {
      const peer = bodies[1-i], board = boards[i], [frame, az] = heading(b.R);
      const rel = mv(frame, peer.p.map((x, k) => x - b.p[k]));
      const peerYaw = heading(peer.R)[1] - az;
      const command = pilots[i]({relative:rel, flow:mv(frame,b.v), bearing:board.eh.slice(),
        peerHeading:[Math.cos(peerYaw),Math.sin(peerYaw)], height:b.p[2], dt:2*DT, yaw:az});
      if (!Array.isArray(command) || command.length !== 3 || !command.every(Number.isFinite))
        throw Error('Pilot must return three finite numbers');
      board.eh = command.slice(0,2).map(x => clip(x,-1,1));
      board.ev = [0,clip(command[2],-1,1)];
      return board.call(b, peer.p);
    });
    bodies.forEach((b, i) => b.step(commands[i]));
    const gapNow = Math.hypot(...bodies[0].p.map((x,k) => x-bodies[1].p[k]));
    observeGap?.(gapNow, Math.atan2(bodies[0].p[1] - bodies[1].p[1], bodies[0].p[0] - bodies[1].p[0]));
    minimum = Math.min(minimum,gapNow);
    for (const b of bodies) {
      zError = Math.max(zError, Math.abs(b.p[2]-0.20));
      tilt = Math.max(tilt, Math.acos(clip(b.R[2][2],-1,1)));
    }
    if (tick*DT >= 2) {
      tailCount++;
      good += Number(gapNow >= .065 && gapNow <= .13);
      const v = bodies.map(b => b.v.slice(0,2));
      alignment += dot(v[0],v[1]) / Math.max(1e-8, Math.hypot(...v[0])*Math.hypot(...v[1]));
    }
    if ((tick+1)%100===0) trace.push({t:bodies[0].t,p:bodies.map(b=>b.p.slice())});
  }
  const travel = Math.min(...bodies.map((b,i)=>Math.hypot(b.p[0]-starts[i][0],b.p[1]-starts[i][1])));
  const metrics = {minimum,zError,tilt,band:good/tailCount,alignment:alignment/tailCount,travel};
  const pass = minimum >= .025 && zError <= .05 && tilt < 80*Math.PI/180 &&
    metrics.band >= .9 && metrics.alignment >= .8 && travel >= .12;
  return {scene,metrics,pass,trace};
}

module.exports = {run, DT};

if (require.main === module) {
  const pilot = require(path.resolve(process.argv[2] || './pilot.cjs'));
  const scenes = JSON.parse(fs.readFileSync(process.argv[3] || path.join(__dirname,'dev.json')));
  const results = scenes.map(scene => run(pilot,scene));
  if (process.argv[4]) fs.writeFileSync(process.argv[4],JSON.stringify(results),{flag:'wx'});
  console.table(results.map(({pass,metrics},i)=>({case:i+1,pass,...metrics})));
}
