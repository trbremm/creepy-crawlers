// Matched synthetic recordings and closed-loop rolls. Physical devices are not connected.
(function(root) {
  'use strict';
  const node = typeof module !== 'undefined';
  const {RollingBall, floors, dt} = node ? require('./twin.js') : root.BoltTwin;
  const {Brain, Needs} = node ? require('./echo.js') : root.BoltMind;
  const ear = node ? require('./tapear.js') : root.TapEar;
  const mix = (node ? require('./tapear-weights.js') : root.TapEarWeights).mix;
  const rotate = ([a,b],p) => [a*Math.cos(p)-b*Math.sin(p),a*Math.sin(p)+b*Math.cos(p)];
  function roll(ball,power) {
    const before = ball.velocity[0];
    ball.step(power,power);
    return (ball.velocity[0]-before)/(dt*9.81);
  }
  function instrument(seed,pose,rock) {
    const r = ear.rng(seed);
    const noise = () => r.uniform(-1,1);
    let pitch = pose, measured = pose;
    return (a,tap) => {
      pitch += .24*(pose+rock*a-pitch);
      measured += .65*(pitch-measured);
      const angle = measured+.008*noise();
      return {angle, acc:rotate([a+tap,1],pitch).map(v=>v+.009*noise())};
    };
  }
  class Listener {
    constructor(kind,seed) {
      this.kind = kind;
      this.onset = root.KnockPorts[seed].onset;
      if (kind==='ear' || kind==='predicted') {
        this.model = new RollingBall();
        this.model.th = 0;
      }
      this.last = null;
      this.age = Infinity;
      this.side = 1;
      this.hear = kind.startsWith('ear') && ear.stream(mix,ear.sphere(16,716));
    }
    step({acc,angle},power) {
      this.baseline ??= acc;
      const [x,z] = rotate(acc,-angle);
      const expected = this.model ? roll(this.model,.88*power) : 0;
      const aligned = [x,z-1];
      const predicted = [x-expected,z-1];
      const delta = aligned.map((v,i)=>v-(this.last || aligned)[i]);
      const start = this.before || this.last || aligned;
      const excursion = [this.last || aligned, aligned].map(v=>v[0]-start[0]);
      this.before = this.last;
      this.last = aligned;
      const raw = acc.map((v,i)=>v-this.baseline[i]);
      const v = {raw,aligned,predicted,delta,learned:delta,ear:predicted,earDelta:delta}[this.kind];
      const score = this.hear ? this.hear([v[0]/.009,0,v[1]/.009],dt) : Math.hypot(...v);
      const high = this.kind==='learned' ? this.onset[0]*score+this.onset[1]>0
        : score > (this.hear ? .5 : .14);
      this.age++;
      const pulse = high && !this.above && this.age>=6;
      this.above = high;
      if (pulse) {
        this.age = 0;
        this.side = Math.sign(Math.abs(excursion[0])>Math.abs(excursion[1]) ? excursion[0] : excursion[1]) || 1;
      }
      return {score,pulse,side:this.side,expected,x};
    }
  }

  function trial({seed=1,world=11,rock=.93,floor='nominal',pose=.4,side=1,
    taps=[105,141],strength=.24,mode='hungry',kind='learned',options={},length=210,
    schedule=null,disconnect=false,imposed=null}={}) {
    const ball = new RollingBall(floors[floor]);
    ball.th = 0;
    const sense = instrument(world,pose,rock);
    const listener = new Listener(kind,seed);
    const brain = new Brain(seed,options);
    const needs = !schedule && !imposed && new Needs();
    let power = 0;
    const rows = [];
    for (let t=0; t<length; t++) {
      const a = roll(ball,power);
      const tap = taps.reduce((sum,k)=>sum+side*strength*([1,-.25,.1][t-k]??0),0);
      const obs = sense(a,tap);
      const heard = listener.step(obs,power);
      // A meal or prior work changes the counter state. No mode enters the gates.
      const state = imposed || (schedule ? [0,0] : needs.step(
        mode==='fed' && t%30===0 ? 1 : 0,
        mode==='tired' && t<100 ? 1 : Math.abs(power)/100));
      const choice = brain.step(heard.pulse && !disconnect,state,heard.side);
      power = schedule ? schedule(t) : choice.motor;
      rows.push({t,...obs,...heard,...choice,detected:heard.pulse,power,
        pos:ball.pos[0]-1,velocity:ball.velocity[0],a,wall:ball.hitWall});
    }
    return rows;
  }
  const api = {trial, Listener};
  if (node) module.exports = api;
  else root.EchoRoll = api;
})(globalThis);
