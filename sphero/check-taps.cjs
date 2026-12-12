const assert = require('node:assert/strict');
const {parse,analyze,simulate,follow} = require('../docs/bolt/taps.js');
const {RollingBall} = require('../docs/bolt/twin.js');

function fixture(hz, offset, taps, axis='z') {
  return Array.from({length:3*hz},(_,i)=>{
    const t=(i+offset)/hz;
    const p={t,x:0,y:0,z:1};
    p[axis]+=.001*Math.sin(i*37)+Number(taps.some(tap=>t>=tap && t<tap+.025));
    return p;
  });
}
for (const hz of [10,25,50,100]) {
  const scores=[];
  for (const [taps,want] of [[[],'listen'],[[1.2],'listen'],[[1.2,1.52],'follow'],[[1.2,2],'stop']]) {
    let correct=0;
    for (let j=0;j<100;j++) {
      const {goal}=analyze(fixture(hz,(j+.5)/100,taps,'xyz'[j%3]));
      correct+=Number(goal===want);
    }
    if (hz>=50 || want==='listen') assert.equal(correct,100);
    scores.push(correct);
  }
  console.log(hz,'Hz, quiet / single / quick / spaced per 100',scores);
}
const quick=fixture(50,.5,[1.2,1.52]);
const text=quick.map(({t,...accelerometer})=>JSON.stringify({
  event:'sample',host_t:t+53000,raw:{accelerometer}
})).join('\n');
assert.equal(analyze(parse(text)).goal,'follow');
assert.equal(analyze(quick.filter(p=>p.t<1.26 || p.t>1.49)).goal,'listen');
assert.equal(analyze(fixture(100,.1,[1.2,1.25,1.3])).peaks.length,1);
assert.throws(()=>analyze(quick.slice().reverse()));
assert.throws(()=>parse('{"event":"sample"}'));
for (const goal of ['listen','stop']) {
  const ball=new RollingBall();
  follow(ball,()=>({goal,peaks:[]}));
  assert.equal(ball.distance,0);
}
let count=0;
assert.equal(follow(new RollingBall(),()=>({goal:count++?'stop':'follow',peaks:[{value:.5}]})).length,2);
for (const [n,r,offset] of [[16,.5,0],[24,.55,.5]]) {
  for (const surface of ['smooth','uneven','flat']) {
    let near=0,stops=0;
    for (let i=0;i<n;i++) {
      const a=2*Math.PI*(i+offset)/n;
      const source=[1+r*Math.cos(a),.75+r*Math.sin(a)];
      const path=simulate(source,surface);
      assert.equal(path[0].goal,'follow');
      assert(path.length<=40);
      const [x,y]=path.at(-1).pos;
      near+=Number(Math.hypot(x-source[0],y-source[1])<=.15);
      stops+=path.length;
      if (surface==='flat') assert.deepEqual(path,simulate([0,0],'flat'));
    }
    console.log(surface,near,'/',n,'within 15 cm, mean stops',stops/n);
    if (surface==='smooth') assert(near>n/2);
    if (surface==='flat') assert.equal(near,0);
  }
}
