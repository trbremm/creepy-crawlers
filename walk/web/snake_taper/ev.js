process.env.LAM='0'; const { episode, th0 } = require('./es.js'); const fs=require('fs');
const C = { 'old rule, old joints': [th0, 0], 'old rule, tapered': [th0, 0.5] };
C['A s2']=[JSON.parse(fs.readFileSync('snake_t0.5_l0.4_s2.json')),0.5]; for (const s of [11,12,13]) C['B s'+s] = [JSON.parse(fs.readFileSync('snake_b_s'+s+'.json')), 0.5];
for (const [k,[th,tp]] of Object.entries(C)) { const row=[k.padEnd(22)];
  for (const n of [6,12,24,40]) { let g=0,t=0,sp=0; for (let s=0;s<8;s++){ const r=episode(th,n,50000+s*31,3000,tp); g+=r.got; t+=r.turn; sp+=r.speed; } row.push(`n${n}: ${(g/8).toFixed(1)} tg, ${(t/8).toFixed(1)} rad/s, ${(sp/8).toFixed(1)} m/s`); }
  console.log(row.join(' | '), ' Hz', Math.exp(th[0]).toFixed(1)); }
