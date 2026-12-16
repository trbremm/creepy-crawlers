// Isolate the frozen ear of the validated listening board. Ignore the twin motor.
import {loadLive} from '../volumes/robot_live.mjs';
import {readFileSync} from 'node:fs';
import {createInterface} from 'node:readline';
const board=loadLive(JSON.parse(readFileSync(new URL('../volumes/robots/listening.compiled.json',import.meta.url))));
function listen(recording){
  const {p,hard}=board({x_m:0,beat:false,recording}).trace.field.detection;
  return {score:p.at(-1),hit:hard.includes(1000*recording.at(-1).t),hard};
}
if(process.argv.includes('--scan')){
  const frames=readFileSync('frankenbolt-roam/odometry-check.jsonl','utf8').trim().split(/\r?\n/).map(x=>JSON.parse(x)).slice(2);
  const rows=frames.map(f=>({t:f.host_t-frames[0].host_t,...f.raw.accelerometer}));
  const k=rows.findIndex(r=>r.t>1.3);
  const gap=rows[k+1].t-rows[k].t;
  const scan=[];
  for(const width of [.012,.035,.075]){
    let pattern='';
    for(let i=0;i<64;i++){
      const onset=rows[k].t+gap*i/64;
      const signal=rows.map(({t,x,y,z})=>({t,x,y,z:z+.25*Math.exp(-.5*((t-onset)/width)**2)}));
      const detected=listen(signal).hard.some(ms=>Math.abs(ms/1000-onset)<.2);
      pattern+=detected?'#':'.';
    }
    scan.push({width_ms:width*1000,hits:pattern.split('#').length-1,pattern});
  }
  console.log(JSON.stringify({gap_ms:gap*1000,quiet:listen(rows).hard,scan},null,2));
}else{
  const rows=[];
  for await(const line of createInterface({input:process.stdin})){
    const row=JSON.parse(line);
    if(row)rows.push(row);
    console.log(JSON.stringify(rows.length<2?{hit:false}:listen(rows)));
  }
}
