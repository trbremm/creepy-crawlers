import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { createPillbug, course } from '../docs/pillbug/sim.mjs';
import { frozenBoard } from '../docs/pillbug/board.mjs';

const rows=[], samples=[];
const fmt=x=>+x.toFixed(6);
for(const seed of [1,2,3]) for(const terrain of ['smooth','spatial']) {
  for(const schedule of ['fixed','shuttle','behind','stop','held']) {
    const world=course(terrain), board=frozenBoard(seed), control=frozenBoard(seed);
    if(schedule==='held') {
      if(terrain!=='smooth') continue;
      const roll=board.roll;
      board.roll=(scent,need,spent,tips,contact)=>roll(scent,.8,1-.84,tips,contact);
    }
    const bug=createPillbug({world,seed,board});
    let s=bug.snapshot(), moves=0, streak=0, longest=0, empty=null, below=null;
    function move(goal) {
      if(world.stones.some(o=>Math.hypot(...goal.map((v,i)=>v-o.position[i]))<=o.radius)) return;
      bug.setGoal(goal);
      moves++;
    }
    const snap=()=>[s.time,...s.position,s.energy,s.speed,s.curl,s.wants.roll,s.need,s.distanceRolled,...s.goal].map(fmt);
    const trace=[];
    for(let k=0;k<3000;k++) {
      const [x,y]=s.position;
      if(schedule==='shuttle'||schedule==='held'||(schedule==='stop'&&k<500)) {
        if(s.goal[0]>2 && x>=1.9) move([.25,.82]);
        else if(s.goal[0]<.5 && x<=.9) move([2.55,.82]);
      }
      if(schedule==='behind' && k>=100 && k%75===0)
        move([x-1.5*Math.cos(s.heading),y-1.5*Math.sin(s.heading)]);
      bug.step();
      s=bug.snapshot();
      if(s.energy<.005) below??=fmt(s.time);
      if(!s.energy) empty??=fmt(s.time);
      streak=s.posture==='roll'?streak+1:0;
      longest=Math.max(streak,longest);
      if(k%50===49) trace.push(snap());
      if(schedule!=='held' && k%250===249) {
        const {scent,tips,contact}=s.senses;
        assert.equal(s.wants.roll,Math.min(1,Math.max(0,control.roll(scent,s.need,1-s.energy,(tips[0]+tips[1])/2,contact)[0])));
      }
    }
    const end=snap();
    bug.setGoal(s.position);
    for(let k=0;k<250;k++) bug.step();
    const recovery=bug.snapshot();
    rows.push({seed,terrain,schedule,moves,longest:longest/50,below,empty,end,afterCover:[recovery.energy,recovery.curl].map(fmt),trace});
  }
  // Two different input histories, then exactly the same probe at the same location.
  const a=frozenBoard(seed), b=frozenBoard(seed);
  for(let i=0;i<500;i++) {a.roll(.1,1,.8,0,0); b.roll(1,.1,0,1,1);}
  for(const range of [.4,.6,1]) {
    // Use a central start to avoid arena clamping.
    const center={...course(terrain),start:[1.4,.82],heading:0};
    const test=createPillbug({world:center,seed,board:a});
    const scores=[-1,1].map(sign=>{
      test.setGoal([1.4+sign*range,.82]);
      const t=test.snapshot(), {scent,tips,contact}=t.senses;
      const other=b.roll(scent,t.need,1-t.energy,(tips[0]+tips[1])/2,contact)[0];
      assert.equal(t.wants.roll,Math.min(1,Math.max(0,other)));
      return t.wants.roll;
    });
    assert.ok(Math.abs(scores[0]-scores[1])<1e-12);
    samples.push({seed,terrain,range,scores});
  }
}
writeFileSync(new URL('shelter-history.json',import.meta.url),JSON.stringify({columns:
 ['seconds','x','y','reserve','speed','closure','rollWant','need','rolledMetres','goalX','goalY'],rows,samples}));
for(const r of rows) console.log(r.seed,r.terrain,r.schedule,r.moves,r.longest,r.below,r.empty,r.end.slice(3,9).join(' '),r.afterCover.join(' '));
