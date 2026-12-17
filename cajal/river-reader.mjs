import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import {develop} from '../volumes/cajal.mjs';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const {board,trained,trials,jobs}=JSON.parse(readFileSync(0,'utf8'));
const results={};
for(const [name,job] of Object.entries(jobs)){
  let pupil=develop(board,trained);
  const rows=[];
  for(const [n,t] of trials.entries()){
    if(n===143&&job.restart)pupil=develop(board,JSON.parse(JSON.stringify(pupil.save())));
    const socket=pupil.probe();
    const tap=job.force??Number(socket===t.motor);
    const voltage=-job.gain*t[t.blind?(job.test??job.mode):job.mode][tap];
    const report=pupil.report(voltage,{deaf:!!job.deaf});
    const feedback=t.blind||job.freeze?0:(report===t.label?1:-1);
    pupil.finish(feedback,{freezeProbe:!!job.lock});
    rows.push([socket,tap,voltage,report,feedback]);
  }
  results[name]={rows,state:pupil.save()};
}
if(attempts)throw Error('Network attempt');
process.stdout.write(JSON.stringify(results));
