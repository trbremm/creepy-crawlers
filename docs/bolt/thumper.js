// An ideal nondispersive carrier. The field alone knows where the thumper is.
(function(root) {
  'use strict';
  const node=typeof module!=='undefined';
  const {RollingBall,dt}=node?require('./twin.js'):root.BoltTwin;
  const {field,follow}=node?require('./taps.js'):root.TapLab;
  const {steering}=node?require('./helix.js'):root.Helix;
  const {Bank}=node?require('./harmonics.js'):root.Harmonics;
  const tau=2*Math.PI, carrier=10, speed=4;
  function wave(source,surface,{offset=0,delay=true,phase=.7,changeAt=Infinity}={}) {
    const gain=field(source,surface);
    return (pos,t)=>{
      const lag=delay ? Math.hypot(pos[0]-source[0],pos[1]-source[1])/speed : 0;
      const emitted=t-lag;
      // One swelling beat per second. Keep a pilot tone between strikes.
      const cycles=(carrier+offset)*emitted-2*offset*Math.max(0,emitted-changeAt);
      return gain(pos)*(.7+.3*Math.cos(tau*emitted))*Math.cos(tau*cycles+phase);
    };
  }
  // Five real samples per cycle. Compare consecutive complex phasors so
  // crossing +/- pi doesn't reverse the direction of travel.
  function receiver(inspect=false,shape='wound') {
    const {delay,pickup}=steering(shape);
    const bank=inspect ? new Bank() : null;
    let prev=null,cycles=0;
    return (sample,tick)=>{
      delay.tick(sample);
      if (bank) bank.tick(sample);
      if (tick%5!==4) return;
      // Same carrier phase every fifth tick, so the common rotation cancels.
      const {i,q}=pickup.read(delay);
      const delta=prev ? Math.atan2(prev.i*q-prev.q*i,prev.i*i+prev.q*q)/tau : 0;
      cycles+=delta;
      const out={cycles,hz:delta*carrier,amplitude:Math.hypot(i,q)};
      if (bank) {
        out.bands=[8,9,10,11,12].map(k=>({i:bank.i[k]/25,q:bank.q[k]/25}));
        out.spectrum=bank.magnitudes();
        out.pressure=pickup.pressure.slice();
        out.arrow={i,q};
      }
      prev={i,q};
      return out;
    };
  }
  function hunt(signal,mode='phase',tuning='off',rounds=9,inspect=false,shape='wound') {
    const ball=new RollingBall(), mix=receiver(inspect,shape), frames=[];
    ball.pos=[1,.75];
    let tick=0,drift=0,correction=0;
    function hear() {
      const sample=signal(ball.pos,tick*dt);
      const reading=mix(sample,tick++);
      if (!reading) return;
      if (tuning==='always') drift+=.2*(reading.hz-drift);
      if (frames.length) correction+=drift/carrier;
      frames.push({...reading,cycles:reading.cycles-correction,drift,
        hz:reading.hz-drift,pos:ball.pos.slice(),time:tick*dt});
    }
    if (tuning==='startup') {
      for (let k=0;k<105;k++) hear();
      drift=frames.at(-1).cycles/2;
      correction=2*drift;
      for (const f of frames) {
        f.calibrating=true;
        f.cycles-=drift*(f.time-.1);
        f.hz-=drift;
      }
    }
    function compare() {
      // Average a whole thump at rest to cancel the changing envelope.
      while (tick%5) { ball.step(0,0); hear(); }
      const adaptive=tuning==='adaptive';
      for (let k=0;k<55;k++) { ball.step(0,0); hear(); }
      const last=frames.at(-1);
      if (adaptive) {
        // The motors have settled. The change across a full envelope period
        // is the residual oscillator error. Keep previous movement evidence.
        const error=last.cycles-frames.at(-11).cycles;
        drift+=.95*error;
        last.drift=drift;
      }
      const key=mode==='phase'?'cycles':'amplitude';
      const mean=frames.slice(-10).reduce((sum,f)=>sum+f[key],0)/10;
      last.stop=true;
      return {goal:'follow',score:Math.round(mean*10000)/10000};
    }
    const stops=follow(ball,compare,hear,rounds);
    return {frames,stops,hitWall:ball.hitWall,drift};
  }
  const api={wave,receiver,hunt,speed,carrier};
  if (node) module.exports=api;
  else root.Thumper=api;
})(globalThis);
