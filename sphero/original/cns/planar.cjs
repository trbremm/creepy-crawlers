const assert = require('node:assert/strict');
const {arena} = require('../docs/bolt/echo-arena.js');
const {Pilot} = require('../docs/bolt/echo-pilot.js');
const arms = {
  impulse:{hold:7},hungry:{},fed:{mode:'fed'},tired:{mode:'tired'},quiet:{taps:[]},neutral:{disconnect:true},
  continuous:{commit:false,taps:[105,141]},repeated:{taps:[105,141]},clear:{taps:[105,141],history:false}
};
function test(base,offset) {
  const report = [];
  for(const seed of [1,2,3]) for(const floor of ['nominal','slick']) {
    const stats = {};
    for(const [arm,opts] of Object.entries(arms)) {
      let correct=0,still=0,clean=0,expired=0,wall=0;
      const mm = [], first = [];
      for(let k=0;k<12;k++) {
        const angle = (k+offset)*Math.PI/6;
        const rows = arena({world:base+k,seed,floor,angle,...opts,length:235});
        const t = opts.taps?.at(-1)??105;
        const expected = arm==='fed'||arm==='repeated'||arm==='continuous' ? -1 : 1;
        const d = rows[t+80].projection;
        mm.push(Math.round(d*1000));
        if(d*expected>0) correct++;
        still+=Number(rows.every(r=>!r.wheels.some(Boolean)));
        const events = rows.filter(r=>r.pulse).map(r=>r.tick);
        const cleanTrial = String(events)===String(opts.disconnect?[]:opts.taps||[105]);
        clean+=Number(cleanTrial);
        expired+=Number(rows.slice(t+75).every(r=>!r.wheels.some(Boolean)));
        wall+=Number(rows.some(r=>r.wall));
        if(!cleanTrial && !first.length) first.push({k,events});
        assert(rows.every(r=>r.wheels.every(v=>Number.isInteger(v)&&Math.abs(v)<=255)));
      }
      stats[arm]={correct,still,clean,expired,wall,mm,first};
    }
    report.push({seed,floor,stats});
  }
  return report;
}
if(require.main===module) {
  const p=new Pilot();
  for(const tick of [7,0]) assert.deepEqual(p.step({tick}),{fault:true,wheels:[0,0]});
  console.log(JSON.stringify(test(46000,.37),null,2));
}
module.exports={test};
