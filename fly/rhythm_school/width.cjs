'use strict';
const fs=require('node:fs');
const make=require('../../docs/volume/rhythm.js');
const join=require('../../docs/volume/seam.js');
const words=Object.keys(require('./results.json')[1].shuffle).filter(s=>!['SLSLSL','LSLSLS'].includes(s));
const rotate=(s,i)=>s.slice(i)+s.slice(0,i);
function test(seed,r,normalized) {
  const width=1/Math.sqrt(Math.atanh(r));
  const p=require('./rhythm_s'+seed+'.json');
  function trace(word) {
    const tick=make(p), cross=join(width);
    tick({pulse:true,dt:0});
    return [...word].map(c=>{
      const v=tick({pulse:true,dt:c==='S'?.065:.135});
      const mode=cross((v.short-v.long)*(normalized?4*(1-r):1));
      return Math.abs(mode)>=.8 && v.alternating>=.8;
    });
  }
  function change(from,to) {
    const times=[];
    for(let i=0;i<from.length;i++)for(let j=0;j<to.length;j++){
      const before=rotate(from,i).repeat(100);
      const tail=trace(before+rotate(to,j).repeat(50)).slice(before.length);
      const last=tail.findLastIndex(x=>x!==(to==='SL'));
      times.push(last>=tail.length-1?null:last+2);
    }
    return times.includes(null)?null:[Math.min(...times),Math.max(...times)];
  }
  const first=trace('SL'.repeat(100)).indexOf(true);
  const fooled=words.filter(s=>trace(s.repeat(50)).slice(-6).some(Boolean));
  return {seed,r,width,normalized,remaining:r**8,start:first<0?null:first+1,fooled:fooled.length,
    toFood:change('SSLSLL','SL'),toScramble:change('SL','SSLSLL')};
}
const rows=[];
for(const seed of [1,2,3])for(const normalized of [false,true])for(const r of [.5,.65,.75,.85,.95])
  rows.push(test(seed,r,normalized));
console.table(rows.slice(0,10));
fs.writeFileSync(__dirname+'/width.json',JSON.stringify(rows,null,2));
