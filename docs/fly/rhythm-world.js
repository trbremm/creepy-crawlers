// Two possible emitters, one clock. The animal only receives brightness samples.
// Uses the same 1 ms decision and 0.5 ms wing physics steps as creature_handoff.
window.makeLampFlight = function () {
  const {Fly,Brain,DT,heading,mv,ommatidia,makeSensor,makeCadence,makePilot}=window.RhythmFlight;
  const lamps = [[.115,.167,.2],[.115,-.167,.2]];
  const s = {lamps, mode:'A', gap:65, speed:.35, forget:false, hunger:1};
  let sensor, pilot, board, command, parity, next, active, cadence, lit;
  function launch() {
    s.fly = new Fly([-.105,0,.2],0);
    board = new Brain(1,'part','1',false,'off');
    if (window.HyperBench) {
      for (const cell of board.A) cell.materialSlots = [null, HyperPlaces.sum, null];
    }
    board.eH = board.eV = {step:()=>[0,0]};
    command = s.fly.u;
    pilot = makePilot();
    // The sensor reads the rhythm through `cadence`, so a switch can hand it a blank memory.
    sensor = makeSensor({makeCadence:()=>{cadence=makeCadence(); return a=>cadence(a);}});
    lit = -1;
    parity = 0;
    next = 25;
    active = -1;
    Object.assign(s,{ms:0, flashes:[], last:[-Infinity,-Infinity], trail:[],
      strength:0, cue:[0,0], caught:-1, end:'', wait:0});
  }
  function step() {
    if (s.end) {
      if (++s.wait>=480) launch();
      return;
    }
    const f=s.fly, t=s.ms;
    if (t===next) {
      active = {A:0,B:1,split:parity,dark:-1}[s.mode];
      // Forget switch: when a different lamp takes over (not while taking turns), start a blank rhythm memory.
      if (s.forget && s.mode!=='split' && active>=0 && lit>=0 && active!==lit) cadence=makeCadence();
      if (active>=0) lit=active;
      if (active>=0) {
        s.last[active]=t;
        s.flashes.push([t,active]);
        if(s.flashes.length>28) s.flashes.shift();
      }
      next += parity ? 200-s.gap : s.gap;
      parity ^= 1;
    }
    const ring=Array(12).fill(.05);
    if(active>=0 && t-s.last[active]<14) {
      const light=ommatidia(f,lamps[active],'h');
      for(let i=0;i<12;i++) ring[i]=light[i];
    }
    const [frame]=heading(f.R);
    s.cue=sensor(ring,2*DT);
    s.strength=Math.hypot(...s.cue);
    const [forward,left,climb]=pilot({cue:s.cue,hunger:s.hunger,height:f.p[2],
      flow:mv(frame,f.v).slice(0,2),dt:2*DT});
    board.eh=[forward,left];
    board.ev=[0,climb];
    command=board.call(f,[0,0,.2]);
    for(let i=0;i<2;i++) f.step(command);
    s.ms++;
    if (t%8===0) {
      s.trail.push(f.p.slice());
      if(s.trail.length>260) s.trail.shift();
    }
    // Contact and the edges of the display are observer events only.
    s.caught=lamps.findIndex(p=>Math.hypot(...p.map((x,i)=>x-f.p[i]))<=.035);
    if (s.caught>=0) s.end='Reached '+('AB'[s.caught]);
    else if(Math.abs(f.p[0])>.192 || Math.abs(f.p[1])>.30 || f.p[2]<=0 || f.R[2][2]<.17)
      s.end='Out of the clearing';
  }
  launch();
  return Object.assign(s,{step,launch});
};
