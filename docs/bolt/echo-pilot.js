// Simulated 50 Hz sensor-to-wheel controller. No access to the source or plant.
(function(root) {
  'use strict';
  const node = typeof module !== 'undefined';
  const {ShelfController} = node ? require('./twin.js') : root.BoltTwin;
  const {Brain,Needs} = node ? require('./echo.js') : root.BoltMind;
  const norm = v=>Math.hypot(...v);
  const dot = (a,b)=>a[0]*b[0]+a[1]*b[1];
  const sub = (a,b)=>a.map((v,i)=>v-b[i]);
  const axis = th=>[Math.cos(th),Math.sin(th)];
  const zero = ()=>[0,0];

  function orient([left,right],end) {
    return end===1 ? [left,right] : [-right,-left];
  }

  class Pilot {
    constructor({seed=1,hold=70,commit=true,gain=.65,history=true,disconnect=false}={}) {
      this.brain = new Brain(seed,{history});
      this.needs = new Needs();
      this.onset = root.KnockPorts[seed].onset;
      this.hold = hold;
      this.gain = gain;
      this.commit = commit;
      this.disconnect = disconnect;
      this.tick = -1;
      this.age = Infinity;
      this.wheels = zero();
    }
    step(packet) {
      const {tick,acc,pose,meal=0,work} = packet || {};
      const valid = v=>Array.isArray(v) && v.length===2 && v.every(Number.isFinite);
      if (this.fault || tick!==this.tick+1 || !valid(acc) || !valid(pose?.pos) ||
          !valid(pose.velocity) || meal<0 || meal>1 || work<0 || work>1 || ![pose.th,pose.yawRate,meal,work??0].every(Number.isFinite)) {
        this.fault = true;
        return {fault:true,wheels:zero()};
      }
      this.tick = tick;
      // Leveled horizontal acceleration in g, rotated by the measured yaw.
      const [c,s] = axis(pose.th);
      const aligned = [c*acc[0]-s*acc[1],s*acc[0]+c*acc[1]];
      const score = norm(sub(aligned,this.last||aligned));
      const high = this.onset[0]*score+this.onset[1]>0;
      this.age++;
      const pulse = !this.disconnect && high && !this.above && this.age>=6;
      this.above = high;
      if (pulse) {
        const start = this.before||this.last;
        const a = sub(this.last,start), b = sub(aligned,start);
        const v = norm(a)>norm(b)?a:b;
        this.direction = v.map(x=>x/norm(v));
        this.age = 0;
        this.goal = null;
      }
      this.before = this.last;
      this.last = aligned;
      const effort = work ?? norm(this.wheels)/(Math.SQRT2*255);
      const state = this.needs.step(meal,effort);
      const choice = this.brain.step(pulse,state);
      if (choice.motor && !this.goal && this.direction) {
        const displacement = this.direction.map(x=>.0025*choice.motor*x);
        this.goal = pose.pos.map((v,i)=>v+displacement[i]);
        this.end = dot(displacement,[c,s])<0 ? -1 : 1;
        this.until = tick+this.hold;
        this.rest = choice.rest;
        this.steer = new ShelfController();
      }
      let wheels = zero();
      if (this.goal && tick<this.until) {
        const th = pose.th + (this.end===1 ? 0 : Math.PI);
        const [l,r] = this.steer.step({...pose,th},this.goal);
        // Swapping and negating the two motors reverses translation and preserves yaw.
        const facing = Math.max(0,dot(axis(th),sub(this.goal,pose.pos))/
          Math.max(.001,norm(sub(this.goal,pose.pos))));
        const turn = (l-r)/2;
        const drive = this.gain*(l+r)/2*facing;
        wheels = orient([drive+turn,drive-turn],this.end).map(v=>Math.round(v*(1-(this.commit ? this.rest : choice.rest))));
      } else this.goal = null;
      this.wheels = wheels;
      return {...choice,score,direction:this.direction,goal:this.goal,wheels};
    }
  }
  if (node) module.exports = {Pilot,orient};
  else root.EchoPilot = {Pilot};
})(globalThis);
