'use strict';
const {trial} = require('../docs/bolt/echo-roll.js');
const assert = require('node:assert/strict');
const arms = {
  fed:{mode:'fed'}, hungry:{}, tired:{mode:'tired'},
  shared:{mode:'tired',options:{shareHunger:true}},
  noHistory:{options:{history:false}}, neutral:{disconnect:true},
  quiet:{taps:[]}, reference:{kind:'delta'},
  immediate:{options:{settle:false},mode:'fed'}
};
function exam(base=83071) {
  const report = [];
  for(const seed of [1,2,3]) {
    const stats = {};
    const failures = {};
    for(let i=0;i<12;i++) for(const floor of ['nominal','slick']) for(const side of [-1,1]) {
      const gap = [24,36,59][i%3], t = 103+i%5, u = t+gap;
      const opts = {seed,side,floor,world:base+i*193,pose:.65*side,
        rock:[-.93,0,.93][Math.floor(i/3)%3],strength:.17+.05*(i%4),taps:[t,u]};
      const run = {};
      for (const [arm,changes] of Object.entries(arms)) {
        const rows = run[arm] = trial({...opts,...changes});
        const s = stats[arm] ??= {n:0,clean:0,first:0,second:0,v1:0,v2:0,mm:0,still:0,released:0,less:0};
        const events = rows.filter(r=>r.detected).map(r=>r.t);
        const e1 = changes.mode==='fed' ? -side : side;
        const e2 = gap<50 && arm!=='noHistory' ? -side : e1;
        const first = Math.sign(rows.find(r=>r.motor)?.motor || 0)===e1;
        const second = Math.sign(rows[u+5].power)===e2;
        const v1 = Math.sign(rows[t+17].velocity)===e1;
        const v2 = Math.sign(rows[u+17].velocity)===e2;
        const displacement = Math.abs(rows[t+17].pos);
        s.n++;
        s.clean+=Number(String(events)===String(changes.taps||opts.taps));
        s.first+=Number(first);
        s.second+=Number(second);
        s.v1+=Number(v1);
        s.v2+=Number(v2);
        s.mm+=1000*displacement;
        s.still+=Number(rows.every(r=>!r.power));
        s.released+=Number(!rows[t+20].power&&!rows[u+20].power);
        if (run.hungry) s.less+=Number(displacement<.5*Math.abs(run.hungry[t+17].pos));
        if (!(first&&second&&v1&&v2) && !['quiet','neutral','tired'].includes(arm))
          failures[arm] ??= {opts,events,first,second,v1,v2};
        assert(!rows.some(r=>r.wall || !Number.isFinite(r.pos)));
      }
      for (let k=0;k<=u;k++) {
        assert.deepEqual(run.hungry[k].acc,run.noHistory[k].acc);
        assert.equal(run.hungry[k].hunger,run.noHistory[k].hunger);
      }
      assert(run.hungry.some((r,k)=>r.a!==run.neutral[k].a));
    }
    for(const s of Object.values(stats)) s.mm=+(s.mm/s.n).toFixed(3);
    report.push({seed,stats,failures});
  }
  return report;
}
if (require.main===module) console.log(JSON.stringify(exam(),null,2));
module.exports = {exam};
