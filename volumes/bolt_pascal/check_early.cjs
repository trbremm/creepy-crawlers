'use strict';
const assert=require('node:assert/strict');
const d=require('./results/early.json'),names=['stock','held','delay','eager','cancel'];
const count=(rows,p)=>rows.filter(p).length;
const target={single:1,short:-1,g48:-1,g49:-1,g50:1,vetoFirst:1,maskedFirst:1,vetoOnly:0,maskedOnly:0,middle:-1,expired:1,triple:-1};
function good(x,k){
 const q=x.arms[k],s=target[x.k];
 return s===0?q.first===-1:s*q.final>0;
}
for(const k of Object.keys(target)){
 const rows=d.filter(x=>x.k===k);
 console.log(k,'ok',names.map(a=>count(rows,x=>good(x,a))).join('/'),'first',names.map(a=>[...new Set(rows.map(x=>x.arms[a].first))].join(',')).join('/'),'before+',names.map(a=>count(rows,x=>x.arms[a].before>0)).join('/'),'eager vs delay',count(rows,x=>good(x,'eager')&&!good(x,'delay')),count(rows,x=>good(x,'delay')&&!good(x,'eager')));
}
for(const arm of ['delay','eager','cancel']){
 let n=0,error=0,unexpected=0;
 for(const {arms,scenario} of d){
   const {seen,events}=arms[arm];
   assert.deepEqual(seen.map(p=>p.t),scenario.peaks.map(p=>p[0]));
   let prev=-Infinity;
   for(const [i,p] of seen.entries()){
     assert.equal(p.admit,p.first<-.10||p.second<-.10);
     if(p.admit!==(scenario.peaks[i][1]==='true'&&!(scenario.mask&&!i)))unexpected++;
     if(!p.admit)continue;
     const ev=events.find(e=>e.t===p.t+(p.early?0:2));
     n++; if(ev.prior!==Number(p.t-prev<=49))error++;
     prev=p.t;
   }
 }
 console.log(arm,'prior errors',error,n,'unexpected admits',unexpected,'wheel changes vs delay',Array.from(new Set(d.map(x=>x.arms[arm].change.delay))));
}
for(const [a,b] of [['stock','held'],['stock','delay'],['delay','eager'],['delay','cancel'],['stock','cancel']]){
 console.log(a,b,'wins',count(d,x=>!good(x,a)&&good(x,b)),'loss',count(d,x=>good(x,a)&&!good(x,b)),'changes',count(d,x=>x.arms[b].change[a]!==-1));
}
console.log('middle',JSON.stringify(d.find(x=>x.k==='middle').arms.delay));
// Recount with physical true taps retained even when the validator lacks the tail.
target.maskedOnly=1;
target.maskedFirst=-1;
for(const a of names)console.log(a,'physical task',count(d,x=>good(x,a)));
for(const [a,b] of [['stock','delay'],['delay','eager'],['delay','cancel'],['stock','cancel']]){
 console.log(a,b,'physical wins',count(d,x=>!good(x,a)&&good(x,b)),'loss',count(d,x=>good(x,a)&&!good(x,b)));
}
