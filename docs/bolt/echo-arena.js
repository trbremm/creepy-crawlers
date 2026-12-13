(function(root) {
  'use strict';
  const node = typeof module !== 'undefined';
  const {RollingBall, floors, dt} = node ? require('./twin.js') : root.BoltTwin;
  const {Pilot} = node ? require('./echo-pilot.js') : root.EchoPilot;
  const {rng} = node ? require('./tapear.js') : root.TapEar;
  function arena({seed=1,world=11001,mode='hungry',floor='nominal',angle=1.2,
    strength=.24,taps=[105],length=220,...options}={}) {
    const random = rng(world);
    const body = new RollingBall(floors[floor]);
    body.th = 0;
    const start = body.pos.slice();
    const pilot = new Pilot({seed,...options});
    const source = [Math.cos(angle),Math.sin(angle)];
    let wheels=[0,0];
    const rows=[];
    for(let tick=0;tick<length;tick++) {
      const before = body.velocity.slice();
      body.step(...wheels);
      const tap = strength*taps.reduce((v,t)=>v+([1,-.25,.1][tick-t]??0),0);
      const [x,y] = body.velocity.map((v,i)=>(v-before[i])/(dt*9.81)+source[i]*tap);
      const c=Math.cos(body.th),s=Math.sin(body.th);
      const acc = [c*x+s*y,-s*x+c*y].map(v=>v+random.uniform(-.009,.009));
      const pose = {pos:body.pos.slice(),velocity:body.velocity.slice(),th:body.th,yawRate:body.yawRate};
      const result = pilot.step({tick,acc,pose,meal:mode==='fed' && tick%30===0?1:0,
        work:mode==='tired' && tick<100 ? 1 : undefined});
      wheels = result.wheels;
      const pos = body.pos.map((v,i)=>v-start[i]);
      const projection = pos[0]*source[0]+pos[1]*source[1];
      rows.push({...result,tick,acc,pos,th:body.th,projection,wall:body.hitWall,
        target:result.goal?.map((v,i)=>v-start[i])});
    }
    return rows;
  }
  if(node) module.exports={arena};
  else root.EchoArena={arena};
})(globalThis);
