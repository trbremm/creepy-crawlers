import {shareGrip} from './moving-grip.mjs';

// One-way projections of library/twoway.py. The front field holds the new
// input, and the far field echoes the previous last slice's two-vector.
function strip(spec, alpha, full) {
  const {n, head, tail, a, bias, read, offsets, indices, weights} = spec;
  const k = head.length, count = n*k;
  let h = new Float64Array(count+2*k), next = h.slice(), x = 0, y = 0;
  return input => {
    for (let i=0; i<k; i++) {
      h[i] = head[i]*full*input;
      h[k+count+i] = tail[i][0]*x + tail[i][1]*y;
    }
    x = y = 0;
    let sum = 0;
    for (let i=0; i<count; i++) {
      const old = h[i+k];
      let u = bias[i] + a[i]*old;
      for (let j=offsets[i]; j<offsets[i+1]; j++) u += weights[j]*h[indices[j]];
      const v = next[i+k] = old + alpha*(Math.tanh(u)-old);
      sum += read[i][0]*v;
      if (i >= count-k) { x += read[i][0]*v; y += read[i][1]*v; }
    }
    const tmp=h; h=next; next=tmp;
    return sum/n;
  };
}

export function makePair(model) {
  const [fast, slow] = model.strips.map(s => strip(s, model.alpha, model.full));
  return value => {
    const short=fast(value), long=slow(value);
    return {short, long, change:short-long};
  };
}

export function verifyPair(model) {
  for (let reset=0; reset<2; reset++) {
    const step = makePair(model);
    for (const [v,a,b,c] of model.test) {
      const t=step(v);
      if (!(Math.max(Math.abs(t.short-a),Math.abs(t.long-b),Math.abs(t.change-c))<1e-5))
        throw Error('Frozen relay parity failed');
    }
  }
  return model;
}

// Experimental coupling. The learned strips provide the memory. The local
// projection and gain below are an explicit stand-in for a motor reaction.
export function muscleSense(pair) {
  const command=pair.activation[0]-pair.activation[1];
  const travel=Math.sign(command)*pair.velocity;
  const resistance=pair.opposition??0;
  const demand=Math.tanh(2*Math.abs(command));
  const shortfall=demand*Math.max(0,1-Math.tanh(travel/4));
  return {command,travel,resistance,shortfall:Math.tanh(shortfall*(1+Math.tanh(resistance)))};
}

// Each arm has its own state. At 50 Hz the two strips span 60 and 220 ms.
// The pooled effort strip samples at 10 Hz. Neither clock knows the hold age.
export function makeArmSense(model) {
  const states=[], fatigue=makePair(model);
  let clock=0, relief=0;
  return (arm,data)=>{
    const feedback=arm.muscleFeedback;
    const planar=feedback.planar.map(muscleSense);
    const depth=feedback.depth.map(muscleSense);
    const twist=feedback.twist.map(muscleSense);
    arm.self={planar,depth,twist};
    let effort=0;
    for(const [k,section] of arm.capsuleShear.entries()) {
      if(!section) continue;
      const state=states[k]??={unmet:makePair(model),strain:makePair(model)};
      const unmet=state.unmet(Math.max(planar[k].shortfall,depth[k].shortfall,
        twist[k-arm.S.length/2]?.shortfall??0));
      const strain=state.strain(Math.tanh(Math.hypot(...section.strain)/.1));
      section.sense={unmet,strain};
      effort=Math.max(effort,unmet.short*Math.max(0,strain.long));
    }
    if(++clock===5) {
      clock=0;
      relief=Math.min(1,Math.max(0,2.5*fatigue(Math.tanh(3*effort)).long));
    }
    arm.relief=relief;
    shareGrip(arm,data);
  };
}

// Put a ball just into the selected segment in its own frame, as in the
// matched feeding fixtures. This is a setup operation only.
export function placeTestBall(world, segment=8, degrees=90) {
  const {d}=world, arm=world.arms[0];
  const [a,b]=arm.P3.slice(segment,segment+2);
  const angle=degrees*Math.PI/180;
  const radius=world.m.geom_size[3*arm.gid[segment]];
  const [x,y,z]=a.map((v,i)=>{
    const j=9*arm.bid[segment]+3*i;
    return (v+b[i])/2+(radius+.047)*(Math.cos(angle)*d.xmat[j]+Math.sin(angle)*d.xmat[j+1]);
  });
  return world.dropBall(x,z,0,'ball',0,y);
}
