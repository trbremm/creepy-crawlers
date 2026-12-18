// The world supplies one scalar light sensor and measured velocity.
import {createTwin} from '../docs/sphero/twin.mjs';
import {develop} from '../volumes/genesis_bolt.mjs';
import {createInterface} from 'node:readline';
import {createHash} from 'node:crypto';

function lane(brain,{cue,slope},learn,cut){
  const twin=createTwin({parameters:{width:1,height:.3,observeEvery:20},start:[.5,.15]});
  let sample=twin.observe(), ask=null;
  const trace=[];
  for(let i=0;i<12;i++){
    const light=50+(cut?0:80*slope*(sample.position[0]-.5));
    const out=brain.sense({cue,onset:i===0,light,v:sample.velocity[0]},learn);
    if(i===0)ask=out.ask;
    const {drive}=out;
    sample=twin.interval({speed:Math.abs(drive),heading:drive<0?Math.PI:0},{},20);
    trace.push([out.response,drive,sample.position[0]-.5,light,out.activation]);
  }
  return {cue,ask,trace};
}

for await(const line of createInterface({input:process.stdin})){
  const {board,state,lessons=[],exam=[],cut=false,arm}=JSON.parse(line);
  const brain=develop(board,state,arm);
  const lived=lessons.map(row=>lane(brain,row,true,cut));
  const saved=brain.save();
  const tests=exam.map(row=>lane(develop(board,saved,arm),row,false,false));
  const digest=createHash('sha256').update(JSON.stringify(lived)).digest('hex');
  console.log(JSON.stringify({saved,tests,digest,first:lived[0]}));
}
