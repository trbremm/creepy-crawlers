'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {begin,life,choose,tide,sensitivity,actions,schedules,prices,timer,mean}=require('./lifecycle.cjs');
const freeze=require('./results/lifecycle_freeze.json');
assert.deepEqual(freeze.prices,prices);
assert.equal(freeze.memory,require('./results/development_memory.json').plan);
const seed=910099,worlds=schedules(seed,64);
function check({seed:id,b,full:{g},gain,intervals}){
  // Post-hoc rival. Choose the interval on development schedules only.
  const dev=schedules(912000+id,16);
  const calendar=(w,n)=>timer(n).map((a,i)=>a==='wait'&&w.tides[i].shock?'repair':a);
  const hybrid=intervals.map(({period:n})=>({n,score:mean(dev.map(w=>
    life(b,{copy:true},w,{schedule:calendar(w,n)})))})).sort((a,b)=>b.score-a.score)[0];
  let eligible=0;
  const cases={},ages={},events={},paired={};
  for(const world of worlds){
    function run(name,opts={},policy=g){
      const rows=[],net=life(b,policy,world,opts,rows);
      if(policy.copy&&!opts.cold)assert(rows.every(r=>r.taste===world.flavor));
      const c=cases[name]??={scores:[],meals:0,counts:[0,0,0,0]};
      c.scores.push(net);
      for(const row of rows){
        c.meals+=row.meal;c.counts[actions.indexOf(row.action)]++;
        if(name==='full'){
          if(row.action==='replace') ages[row.age]=(ages[row.age]||0)+1;
          const key=(row.shock?'hit':'quiet')+'_'+row.action;
          events[key]=(events[key]||0)+1;
        }
      }
      return rows;
    }
    const clean=run('unhurt',{noDamage:true}),rows=run('full');
    run('hybrid',{schedule:calendar(world,hybrid.n)},{copy:true});
    const fork=rows.findIndex(r=>r.action==='replace'&&!r.damage);
    const schedule=[];
    if(fork>=0){schedule[fork]='extend';eligible++;}
    run('extensionFork',{schedule});
    run('gain',{},gain.g);
    run('timer',{schedule:timer(intervals[0].period)},{copy:true});
    run('never',{schedule:timer(24)});
    run('sibling',{schedule:clean.map(r=>r.action)});
    run('ageless',{noAge:true});run('freeUpkeep',{free:true});
    const cold=run('cold',{cold:true});
    assert.deepEqual(cold.map(r=>r.action),rows.map(r=>r.action));
    for(const block of actions.slice(1))run('without_'+block,{block});
  }
  for(const [name,c] of Object.entries(cases)){
    const dif=c.scores.map((v,i)=>cases.full.scores[i]-v);
    const pairs=dif.filter((_,i)=>!(i%2)).map((v,i)=>(v+dif[2*i+1])/2);
    paired[name]={net:mean(c.scores),food:c.meals/worlds.length,actions:c.counts,
      delta:mean(pairs),wins:pairs.filter(x=>x>1e-8).length,losses:pairs.filter(x=>x< -1e-8).length};
  }
  const forks=[];
  for(const age of [2,3,4,5,6]){
    const worn={...begin(-1),age,pairs:[age,age-1]},hit={...begin(-1),age,pairs:[age,1]};
    hit.damage=1-sensitivity(worn)/sensitivity(hit);
    assert(Math.abs(sensitivity(hit)-sensitivity(worn))<1e-12);
    function probe(s){
      const net=actions.map(action=>mean(worlds.filter(w=>w.flavor===-1).map(w=>{
        const state={...s,pairs:s.pairs.slice()};
        w.tides.slice(age).forEach((t,i)=>tide(state,b,g,i?t:{...t,shock:0},-1,{},i?null:action));
        return state.reserve;
      })));
      return {choice:choose(g,s),net};
    }
    forks.push({age,gain:sensitivity(hit),damage:hit.damage,worn:probe(worn),hit:probe(hit)});
  }
  return {id,hybrid,eligible,copy:g.copy,period:intervals[0].period,paired,ages,events,forks};
}
const lines=freeze.lines.map(check);
for(const l of lines){
 console.log(l.id,l.ages,l.events);
 for(const [k,v] of Object.entries(l.paired))console.log(k,v.net.toFixed(3),v.food.toFixed(2),v.actions.join('/'),v.wins,v.losses);
 for(const f of l.forks)console.log(f.age,f.worn.choice,f.hit.choice,...[f.worn,f.hit].map(p=>p.net.map(x=>x.toFixed(2)).join('/')));
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({seed,lines},null,2)+'\n',{flag:'wx'});
