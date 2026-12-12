// The reference stays on this side of the browser boundary.
const assert=require('node:assert/strict');
const Winding=require('./reference-winding.cjs');
const {steering,wire,circle,sleeve,mirror,Pickup,Delay,nesting}=require('../docs/bolt/helix.js');
const {wave,hunt}=require('../docs/bolt/thumper.js');
const close=(a,b)=>assert(Math.abs(a-b)<1e-10, a+' vs '+b);
const full=steering(), straight=steering('straight'), reversed=steering('mirror');
const restored=steering('twice');
assert.deepEqual(restored.pickup.contacts,full.pickup.contacts);
assert.deepEqual([...reversed.pickup.contacts],[0,4,3,2,1]);
const old=new Winding(10,5);
let worst=0;
const step=(ear,x)=>{
  ear.delay.tick(x);
  return ear.pickup.read(ear.delay);
};
for(let n=0;n<10000;n++) {
  const v=n<50?Math.cos(2*Math.PI*n/5):Math.sin(n*.27)+.6*Math.cos(.0017*n*n);
  old.tick(v);
  const a=step(full,v), b=step(reversed,v), c=step(straight,v), d=step(restored,v);
  const ref=old.read();
  worst=Math.max(worst,Math.hypot(ref.i-a.i,ref.q-a.q));
  close(a.i,b.i); close(a.q,-b.q); assert.deepEqual(a,d);
  if(n>=4 && n<50) {
    close(Math.hypot(a.i,a.q),1);
    close(Math.hypot(c.i,c.q),0);
  }
}
assert(worst<1e-10);
for(let t=0;t<5;t++) step(full,0);
assert.deepEqual(full.pickup.read(full.delay),{i:0,q:0});
console.log('10k steering frames, worst complex error',worst);

// Same sleeve in a mirrored housing: the physical contact IDs reverse,
// but reading the load in world coordinates cancels that frame swap.
const mirroredRails=mirror(full.rails);
const swapped=new Pickup(mirroredRails,full.pins);
assert.deepEqual(swapped.contacts,reversed.pickup.contacts);
const cut=full.pins.map(p=>p.z===2?{...p,x:0,y:0}:p);
const broken=new Pickup(full.rails,cut);
for(let age=0;age<5;age++) {
  const a=step(full,age===0?1:0);
  const world=swapped.read(full.delay);
  close(world.i,a.i); close(world.q,a.q);
  const b=broken.read(full.delay);
  if(age===2) close(Math.hypot(b.i,b.q),0);
  else assert.deepEqual(b,a);
}
for(const size of [5,50]){
  const rails=circle(size), pins=sleeve(size,size);
  const moved=f=>pins.map((p,j)=>{
    const r=rails[(j+1)%size];
    return {x:p.x*(1-f)+r.x*f,y:p.y*(1-f)+r.y*f,z:p.z};
  });
  assert.deepEqual(wire(rails,moved(.49)),wire(rails,pins));
  assert.deepEqual([...wire(rails,moved(.51))],pins.map(p=>(p.z+1)%size));
}
// A pitch change selects another tone without changing the collector.
const rails=circle(50),delay=new Delay(50);
for(let f=8;f<=12;f++) {
  for(let n=0;n<50;n++) delay.tick(Math.cos(2*Math.PI*f*n/50));
  for(let k=8;k<=12;k++) {
    const {i,q}=new Pickup(rails,sleeve(50/k,50)).read(delay);
    close(Math.hypot(i,q),k===f?1:0);
  }
}
const links=nesting(24);
for(let a=1;a<24;a++) for(let b=a+1;b<=24;b++) {
  assert.equal(links.some(e=>e.parent===a && e.child===b),b%a===0);
}
console.log('circle overlaps',links.length);

// Fresh off-grid starts. Only the five pickup contacts change.
const counts={wound:0,straight:0,mirror:0,twice:0};
for(let j=0;j<20;j++) {
  const a=(j+.37)*2*Math.PI/20, r=.45+.012*j;
  const p=[1+r*Math.cos(a),.75+r*Math.sin(a)];
  const sound=wave(p,'flat',{offset:-.05,changeAt:17,phase:a});
  let baseline;
  for (const shape of Object.keys(counts)) {
    const run=hunt(sound,'phase','adaptive',13,false,shape);
    const [x,y]=run.frames.at(-1).pos;
    counts[shape]+=Number(Math.hypot(x-p[0],y-p[1])<=.15);
    if(shape==='wound') baseline=run.stops;
    if(shape==='twice') assert.deepEqual(run.stops,baseline);
  }
}
console.log('within 15 cm on 20 hunts',counts);
assert(counts.wound>counts.straight && counts.wound>counts.mirror);
