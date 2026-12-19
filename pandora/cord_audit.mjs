import {readFileSync,createReadStream} from 'node:fs';
import {createInterface} from 'node:readline';
function close(a,b){
  if(typeof a==='number'&&typeof b==='number')return Math.abs(a-b)<1e-8;
  if(a===b)return true;
  return !!a&&!!b&&typeof a==='object'&&typeof b==='object'&&
    Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>close(a[k],b[k]));
}
import {pair} from '../volumes/hemispheres.mjs';

const {board,practice}=JSON.parse(readFileSync(0,'utf8'));
const brain=pair(board,practice,{rebid:true,offset:true,reverse:true,express:true,audit:true});
let sample,count=0;
for await(const line of createInterface({crlfDelay:Infinity,input:createReadStream(process.argv[2])})){
  if(!line.trim())continue;
  const r=JSON.parse(line);
  if(r.event==='session'&&r.protocol!=='compass-cord-1-reverse')throw Error('wrong protocol');
  if(r.event==='sample')sample=r.sample;
  if(r.event!=='command')continue;
  const {vote,wave,heading}=brain.step(sample);
  const {probes,...actual}=vote??{};
  const logged=r.requested.mind;
  if(!close(vote?actual:null,logged.vote)||!close(wave,logged.wave)||
      !close(heading,r.requested.heading))throw Error('Replay mismatch at '+count);
  if(vote)console.log(JSON.stringify({t:sample.t,actual,probes}));
  sample=null;
  count++;
}
console.log(JSON.stringify({count}));
