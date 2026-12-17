import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {field} from './volumes/spark_ii.mjs';

const g = JSON.parse(readFileSync('frankenbolt-spark-ii/paired/genome.json')).inquiry;
const rows = [];
const gap = (a,b) => Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))*180/Math.PI;
for (let deg=0; deg<360; deg+=15) {
  const angle = deg*Math.PI/180;
  const axis = [Math.cos(angle), Math.sin(angle)];
  const parent = {heading: angle + Math.PI/4};
  for (const place of ['centre','edge']) {
    const init = field(g).save();
    init.time = 0;
    // At the edge the reversed step exits the source square by construction.
    const radius = place==='centre' ? 0 : (g.spacing/2-.0005)/Math.max(...axis.map(Math.abs));
    init.xy = axis.map(x=>-x*radius);
    for (const scale of [1,0,-1]) {
      const roll = axis.map(x=>.02*x);
      const packet = {t:.1,ports:{velocity:roll.map(x=>scale*x),applied_roll:roll}};
      const map = field(g,init);
      const result = map.step(packet,parent,{noCuriosity:true});
      const saved = map.save();
      const stored = Math.max(...saved.sites[0].drag);
      // Clone only the written sites onto the same pre-step activity and clock.
      function read(xy,noResistance=false) {
        const receiver = field(g,{...init,sites:saved.sites,xy});
        const out = receiver.step({t:.1,ports:{velocity:[0,0]}},parent,
                                  {freeze:true,noCuriosity:true,noResistance});
        return gap(out.heading,parent.heading);
      }
      const turn = gap(result.heading,parent.heading);
      const here = read(saved.xy), there = read(init.xy), cut = read(init.xy,true);
      assert(Math.abs(turn-here)<1e-9 && cut<1e-9);
      assert(scale===1 ? stored<1e-12 && turn<1e-9 : stored>0 && there>0);
      if (place==='edge' && scale===-1) assert(turn<1e-9);
      rows.push({deg,place,scale,stored,turn,here,there,cut});
    }
  }
}
console.log(JSON.stringify(rows));
