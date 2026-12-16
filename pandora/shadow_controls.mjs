// Follow-up after the quiet browser habitat differed from the noisy school.
import {readFileSync} from 'node:fs';
import {habitat,childhood,random,distance} from '../docs/frankenbolt/habitat.mjs';
const board=JSON.parse(readFileSync(new URL('../docs/frankenbolt/newborn.json',import.meta.url)));
const counts={};
import {extended} from '../docs/frankenbolt/extended.mjs';
for(const longer of [false,true]){
for(const paired of [true,false]){
  for(let seed=701;seed<=732;seed++){
    const {brain}=longer?extended(board,seed,paired):childhood(board,seed,paired);
    for(let room=0;room<4;room++){
      for(const condition of ['noisy','quiet','brighter','shuffled']){
        const rng=random(seed*883+room);
        const home=habitat(board,seed,condition==='shuffled'?brain.rest.slice().reverse():brain.rest,
                           [.35,.55,.8,1.1][room]);
        const onset=10+Math.floor(rng()*9), base=44+room*12;
        let shadow;
        for(let t=0;t<onset+12;t++){
          if(t===onset)shadow=home.position();
          const noise=2*(rng()-.5);
          home.tick({lamp:base,shadow,noise:condition==='quiet'?0:noise,
            depth:(condition==='brighter'?-1:1)*(.55+.035*room)},{freeze:true});
        }
        const key=(longer?'long-':'')+(paired?'paired':'independent')+'-'+condition;
        counts[key]=(counts[key]??0)+Number(distance(home.position(),shadow)>=.11);
      }
    }
  }
}
}
console.log(JSON.stringify(counts,null,2));

