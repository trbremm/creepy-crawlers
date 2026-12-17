import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {observer} from './observer.mjs';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const groups=JSON.parse(readFileSync(0,'utf8'));
const records=JSON.parse(readFileSync(process.argv[2],'utf8'));
const result=records.map(windows=>{
  assert.equal(windows.length,80);
  const viewers=groups.map(g=>observer(g,40));
  windows.forEach((v,t)=>{
    assert.equal(v.length,256);
    for(const eye of viewers){
      eye.choose();
      eye.observe(v,t);
    }
  });
  const hits=[0,1,2].map(j=>viewers.reduce((n,eye)=>
    n+eye.rows.slice(40).filter(row=>row[j][1]>.25).length,0));
  return {hits,viewers};
});
assert.equal(attempts,0);
process.stdout.write(JSON.stringify(result));
