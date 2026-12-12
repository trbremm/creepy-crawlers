const assert=require('node:assert/strict');
const {wave,receiver,hunt}=require('../docs/bolt/thumper.js');
const {dt}=require('../docs/bolt/twin.js');
for (const v of [-.2,0,.2]) {
  const mix=receiver(), sound=wave([1,.75],'flat');
  let reading;
  for (let k=0;k<105;k++) reading=mix(sound([.5+v*k*dt,.75],k*dt),k);
  const shift=reading.cycles/2;
  console.log('moving at',v,'m/s, mean shift',shift,'Hz');
  assert(Math.abs(shift-2.5*v)<.01);
}
const dead=p=>hunt(wave(p,'flat',{delay:false})).stops;
assert.deepEqual(dead([.3,.4]),dead([1.5,1.3]));
for (const [n,r,offset] of [[16,.5,0],[24,.55,.5]]) {
  for (const [mode,surface,options] of [
    ['amplitude','uneven',{}], ['phase','uneven',{}], ['amplitude','flat',{}],
    ['phase','flat',{}], ['phase','smooth',{}], ['phase','flat',{delay:false}],
    ['phase','flat',{offset:.05}]
  ]) {
    let near=0, walls=0, seconds=0;
    for(let i=0;i<n;i++) {
      const a=2*Math.PI*(i+offset)/n;
      const source=[1+r*Math.cos(a),.75+r*Math.sin(a)];
      const {frames,stops,hitWall}=hunt(wave(source,surface,{...options,phase:a}),mode);
      const end=frames.at(-1);
      walls+=Number(hitWall);
      seconds+=end.time;
      assert(stops.length<=40);
      if(Math.hypot(source[0]-end.pos[0],source[1]-end.pos[1])<=.15) near++;
    }
    console.log(mode,surface,options,near,'/',n,'near, walls',walls,'mean seconds',Math.round(seconds/n));
    if (mode==='phase' && !Object.keys(options).length) assert(near>n/2);
    if (options.delay===false || (mode==='amplitude' && surface==='flat')) assert.equal(near,0);
  }
  if (process.argv.includes('--pilot')) break;
}
if (!process.argv.includes('--pilot')) for(const offset of [-.05,.05]) {
  for(const calibrate of [false,true]) {
    let near=0;
    for(let i=0;i<20;i++) {
      const a=2*Math.PI*(i+.33)/20;
      const p=[1+.6*Math.cos(a),.75+.6*Math.sin(a)];
      const run=hunt(wave(p,'flat',{offset,phase:a}),'phase',calibrate?'startup':'off');
      const end=run.frames.at(-1).pos;
      near+=Number(Math.hypot(p[0]-end[0],p[1]-end[1])<=.15);
    }
    console.log({offset,calibrate,near,total:20});
    if(calibrate) assert(near>10);
  }
}
for (const [n,r,rot,offset,changeAt] of [[16,.5,0,.05,12],[24,.57,.17,-.05,17]]) {
  for(const tuning of ['startup','always','adaptive']) {
    let near=0,tracked=0;
    for(let i=0;i<n;i++) {
      const a=2*Math.PI*(i+rot)/n;
      const p=[1+r*Math.cos(a),.75+r*Math.sin(a)];
      const run=hunt(wave(p,'flat',{offset,phase:a,changeAt}),'phase',tuning);
      const end=run.frames.at(-1).pos;
      near+=Number(Math.hypot(p[0]-end[0],p[1]-end[1])<=.15);
      tracked+=Number(Math.abs(run.drift+offset)<.005);
    }
    console.log({changeAt,tuning,near,tracked,total:n});
    if(tuning==='adaptive') {
      assert.equal(near,n);
      assert.equal(tracked,n);
    }
  }
  if(process.argv.includes('--pilot')) break;
}
if(!process.argv.includes('--pilot')) for(const rounds of [9,13]) {
  for(const tuning of ['startup','always','adaptive']) {
    let near=0,worst=0;
    for(let i=0;i<48;i++) {
      const p=[.06+1.88*(i%8)/7,.06+1.38*Math.floor(i/8)/5];
      const f=hunt(wave(p,'flat',{offset:-.05,changeAt:17}),'phase',tuning,rounds).frames.at(-1);
      const d=Math.hypot(f.pos[0]-p[0],f.pos[1]-p[1]);
      near+=Number(d<=.15);
      worst=Math.max(worst,d);
    }
    console.log({rounds,tuning,near,total:48,worst});
  }
}
