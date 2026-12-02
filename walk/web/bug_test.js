const S=require('./sim.js'); global.window={};
const R={}; eval(require('fs').readFileSync('./rules.js','utf8').replace(/^window\.RULES\s*=\s*/,'R.x=')); const RU=R.x||window.RULES;
const th=RU.target_legg_6_3.concat(new Array(10).fill(0));
const presets={insect:[0,3,0],spider:[4,0],centipede:[0,1,1,1,1,1,1,1,1,0],milli:[0,2,2,2,2,2,2,2,2,2,0],cater:[0,1,1,1,0,0,1,1,1,1,0,1],crawler6:[3]};
for(const [k,sp] of Object.entries(presets)){ for(const bend of [0,1]){ let sum=0,turn=0;
 for(let rep=0;rep<4;rep++){ const e=new S.Bug(sp); let o=e.reset(); const L=new S.LegRule(th,'legf',{}); L.reset(e);
 for(let t=0;t<300;t++){ o=e.step(L.act(o,0),0);} sum+=Math.hypot(...e.pos);
 const e2=new S.Bug(sp); o=e2.reset(); const L2=new S.LegRule(th,'legf',{}); L2.reset(e2); for(let t=0;t<300;t++){ o=e2.step(L2.act(o,0.6),bend?0.6:0);} turn+=e2.th; }
 console.log(k,'bend',bend,'legs',new S.Bug(sp).n,'m in 6s',(sum/4).toFixed(1),'turn rad in 6s (cmd .6)',(turn/4).toFixed(2)); }}
