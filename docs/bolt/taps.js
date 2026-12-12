// Stationary recordings only. The detector never talks to a motor.
(function (root) {
  'use strict';
  const median = xs => {
    const sorted = xs.slice().sort((a,b) => a-b);
    return sorted[Math.floor(sorted.length/2)];
  };
  function parse(text) {
    const rows = [];
    for (const line of text.split(/\r?\n/)) {
      if (!line.trim()) continue;
      const {event,host_t,raw} = JSON.parse(line);
      if (event !== 'sample') continue;
      const {x,y,z} = raw?.accelerometer ?? {};
      if (![host_t,x,y,z].every(Number.isFinite)) throw Error('Expected timed x, y, z accelerometer samples.');
      rows.push({t:host_t,x,y,z});
    }
    if (!rows.length) throw Error('No BOLT samples in this recording.');
    return rows;
  }

  function analyze(rows, threshold) {
    const points=[], peaks=[], events=[];
    let goal='listen';
    const elapsed = rows.map(({t,x,y,z},i) => {
      if (![t,x,y,z].every(Number.isFinite) || (i && t<=rows[i-1].t))
        throw Error('Need finite samples in increasing time order.');
      return t-rows[0].t;
    });
    const duration = elapsed.at(-1) || 0;
    const hz = duration ? (rows.length-1)/duration : 0;
    const quiet = rows.filter((_,i) => elapsed[i]<1);
    if (quiet.length < 3) return {points,peaks,events,goal,hz,threshold:0};
    const [a,b,c] = ['x','y','z'].map(k => median(quiet.map(r=>r[k])));
    rows.forEach(({x,y,z},i) => points.push({t:elapsed[i],value:Math.hypot(x-a,y-b,z-c)}));
    const noise = points.slice(0,quiet.length).map(p=>p.value);
    const baseline = median(noise);
    if (!(Number.isFinite(threshold) && threshold>0))
      threshold = Math.max(1e-6, baseline*3, baseline+8*median(noise.map(v=>Math.abs(v-baseline))));
    // Merge ringing, reject sustained changes of pose and allow a quiet tail
    // before recognizing a pulse. A data gap interrupts the rhythm.
    let burst=null, previous=null, last=0;
    for (const p of points) {
      if (p.t<1) continue;
      if (last && p.t-last>.16) { previous=null; burst=null; }
      last=p.t;
      if (burst && p.t-burst.end>=.12) {
        if (burst.end-burst.start<=.15) {
          const hit=burst.top;
          peaks.push(hit);
          const gap=previous ? hit.t-previous.t : Infinity;
          const command=gap>=.18-1e-9 && gap<=.46+1e-9 ? 'follow' :
            gap>=.65-1e-9 && gap<=1.1+1e-9 ? 'stop' : null;
          if (command) {
            goal=command;
            events.push({t:p.t,goal});
            previous=null;
          } else previous=hit;
        } else previous=null;
        burst=null;
      }
      if (p.value>threshold) {
        if (!burst) burst={start:p.t,top:p};
        burst.end=p.t;
        if (p.value>burst.top.value) burst.top=p;
      }
    }
    return {points,peaks,events,goal,hz,threshold};
  }

  // Toy plant. Only the field knows the source. Same synthetic force per strike.
  function field(source,surface) {
    return ([x,y]) => {
      if (surface==='flat') return .5;
      const distance = Math.hypot(x-source[0],y-source[1]);
      const gain = surface==='uneven' ? 1+.45*Math.sin(17*x)*Math.cos(14*y) : 1;
      return gain/(1+4*distance);
    };
  }
  function probe(ball,target,onTick) {
    // Handwritten low-speed waypoint servo in the twin, using exact own pose.
    for (let t=0;t<300;t++) {
      const dx=target[0]-ball.pos[0], dy=target[1]-ball.pos[1], r=Math.hypot(dx,dy);
      const angle=Math.atan2(dy,dx)-ball.th;
      const error=Math.atan2(Math.sin(angle),Math.cos(angle));
      const turn=r<.012 ? 0 : Math.max(-130,Math.min(130,160*error-20*ball.yawRate));
      const drive=r>.012 && Math.abs(error)<.35 ? Math.max(-65,Math.min(85,900*r+12-410*ball.speed)) : 0;
      ball.step(drive+turn,drive-turn);
      if (onTick) onTick();
      if (ball.hitWall) return false;
      if (r<.012 && ball.speed<.003 && Math.abs(ball.yawRate)<.04) return true;
    }
    return false;
  }
  function follow(ball,measure,onTick,rounds=9) {
    const log=[];
    let goal='listen';
    const record=()=>{
      const pos=ball.pos.slice();
      const heard=measure(pos);
      if (heard.goal!=='listen') goal=heard.goal;
      const strength=heard.score ?? heard.peaks[0]?.value ?? 0;
      log.push({pos,strength,goal});
      return {pos,strength,heard:heard.score!==undefined || strength>0};
    };
    let best=record();
    if (goal!=='follow') return log;
    const directions=[[1,0],[0,1],[-1,0],[0,-1]];
    let step=.16;
    for (let round=0;round<rounds;round++) {
      const origin=best;
      for (const [dx,dy] of directions) {
        const x=origin.pos[0]+step*dx, y=origin.pos[1]+step*dy;
        if (x<.06 || x>1.94 || y<.06 || y>1.44) continue;
        if (!probe(ball,[x,y],onTick)) return log;
        const current=record();
        if (goal!=='follow' || !current.heard) return log;
        if (current.strength>best.strength) best=current;
      }
      if (best===origin) step*=.5;
      if (step<.05) break;
    }
    if (probe(ball,best.pos,onTick)) record();
    return log;
  }
  function simulate(source,surface) {
    const {RollingBall} = typeof module!=='undefined' ? require('./twin.js') : root.BoltTwin;
    const ball=new RollingBall();
    ball.pos=[1,.75];
    const signal=field(source,surface);
    let first=true;
    return follow(ball,pos=>{
      // The first double knock requests following. Subsequent isolated taps
      // are independent stationary strength readings after each move.
      const strength=signal(pos);
      const rows=Array.from({length:105},(_,i)=>({t:i/50,x:0,y:0,
        z:1+((i===60 || (first && i===75)) ? strength : 0)}));
      first=false;
      return analyze(rows);
    });
  }
  const api={parse,analyze,simulate,follow,field};
  if (typeof module!=='undefined') module.exports=api;
  else root.TapLab=api;
})(globalThis);
