'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {Brain,Memory}=require('./snapshot/docs/bolt/echo.js');
const src=fs.readFileSync(require.resolve('./snapshot/docs/bolt/echo.js'),'utf8');
const s=src.replace('this.prior = this.previous || older;', 'this.prior = this.port;');
assert.notEqual(s,src);
const box={exports:{}};
new Function('module','require',s)(box,require('node:module').createRequire(require.resolve('./snapshot/docs/bolt/echo.js')));
const rows=[];
for(const seed of [1,2,3])for(const gap of [39,45,49,50,54])for(const kind of ['normal','veto','absent','missingTail','missingBoth']){
 const raw=kind!=='absent',admit=raw&&!['veto','missingBoth'].includes(kind);
 const m=new Memory(seed),b=new Brain(seed),ports={};
 for(const k of ['force','raw','accepted','window','saved'])ports[k]=new box.exports.Brain(seed);
 let prev=0,lastRaw,lastAccepted,info={},motors={};
 for(let t=0;t<=gap+9;t++){
   const first=t===0,peak=t===gap;
   const [recent,older]=m.step(peak||first&&admit);
   if(peak)info={force:1,raw:Number(t-lastRaw<=49),accepted:Number(t-lastAccepted<=49),window:Number(t-lastRaw>=40&&t-lastRaw<=49),saved:prev||older};
   if(first&&raw)lastRaw=t;
   if(first&&admit)lastAccepted=t;
   prev=recent;
   const pulse=t===2&&admit||t===gap+2;
   const native=b.step(pulse,[.7,0]);
   for(const [k,p] of Object.entries(ports)){
     p.port=info[k]??0;
     const o=p.step(pulse,[.7,0]);
     if(k==='saved')assert.deepEqual(o,native);
     if(t===gap+7)motors[k]=o.motor;
   }
 }
 rows.push({seed,gap,kind,raw,admit,info,motors});
}
for(const k of ['force','raw','accepted','window','saved'])console.log(k,rows.filter(x=>x.info[k]!==x.info.saved).length,rows.filter(x=>Math.sign(x.motors[k])!==Math.sign(x.motors.saved)).length);
fs.writeFileSync(process.argv[2],JSON.stringify(rows),{flag:'wx'});
