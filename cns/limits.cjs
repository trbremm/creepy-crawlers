const {trial} = require('../docs/bolt/echo-roll.js');
for(const seed of [1,2,3]) {
  const misses=[], mixed=[];
  for(let gap=6;gap<=60;gap++) {
    const u=105+gap;
    const rows=trial({seed,taps:[105,u],imposed:[1,0]});
    const commands=rows.slice(u+5,u+12).map(r=>r.motor);
    const target=gap<50?-1:1;
    if (Math.sign(commands[0])!==target) misses.push(gap);
    if (commands.some(v=>Math.sign(v)!==target)) mixed.push({gap,commands});
  }
  const weak={};
  for(const strength of [.08,.1,.12,.14,.17]) {
    const score = {timely:0,correct:0,late:0};
    for(let world=35000;world<35040;world++) {
      const side=world%2?1:-1;
      const rows=trial({seed,world,side,strength,taps:[105],imposed:[1,0],length:128});
      const onset=rows.find(r=>r.detected);
      if(onset && onset.t>=105 && onset.t<=107) {
        score.timely++;
        score.late+=+(onset.t>105);
        score.correct+=+(onset.side===side);
      }
    }
    weak[strength]=score;
  }
  console.log(JSON.stringify({seed,misses,mixed,weak}));
}
