// Replay actual T1 light traces into the verified exploration circuit.
import {readFileSync} from 'node:fs';
import {explorer} from './first_want.mjs';
import {actions} from './light_mind.mjs';
const {cfg,episodes}=JSON.parse(readFileSync(0,'utf8'));
const pool=actions(cfg.table).filter(a=>a.name==='wait'||(a.slot===30&&['east','north'].includes(a.name)));
const brain=explorer(cfg),cut=explorer(cfg,brain.memory,'cut');
const log=[];
for(const e of episodes){
  const a=brain.choose(pool);
  if(a.name!==e.name||e.trace.length!==37)throw Error('Broken physical history');
  log.push(brain.observe(a,e.trace));
}
const action=brain.choose(pool);
console.log(JSON.stringify({action,withoutProgress:cut.choose(pool).name,
  priorities:Object.fromEntries(pool.map(a=>[a.name,brain.rank(a)])),log,memory:brain.memory}));
