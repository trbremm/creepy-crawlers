// node docs/spider/check.js [keeper]: the JS spider against Python's reference run (spider/export_js.py -> spider/results/js_ref_<keeper>.json)
const fs = require('fs'), path = require('path'); const S = require('./spider.js');
const parts = JSON.parse(fs.readFileSync(path.join(__dirname, 'parts.json'))); S.load(parts);
const k = process.argv[2] || 'hand', ref = JSON.parse(fs.readFileSync(path.join(__dirname, '../../spider/results', `js_ref_${k}.json`)));
const sp = new S.Spider({ frame: ref.frame, th0: ref.th0, keeper: k }); let worst = 0, firstBad = -1, n = 0;
for (const r of ref.ticks) {
  const e = Math.hypot(sp.p[0] - r.p[0], sp.p[1] - r.p[1]); if (e > worst) worst = e; if (e > 1e-3 && firstBad < 0) firstBad = r.t;
  if (sp.mode !== r.mode && firstBad < 0) firstBad = r.t; sp.step(); n++;
}
console.log(`${k}: ${n} ticks, worst place error ${worst.toExponential(2)} m, first tick off by > 1 mm or in another mode: ${firstBad}; JS mode ${sp.mode}, radii ${sp.rsegs.length}, glue ${sp.anch.length}`);
