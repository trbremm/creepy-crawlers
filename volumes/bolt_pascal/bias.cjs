const data=require('./results/sensed_hold.json');
const assert=require('node:assert/strict');
const results=[];
for(const group of ['hungry','blocked','fed','tired']){
 const a=data.filter(x=>x.group===group);
 for(const k of ['acc','cmd']){
   const marks=a.map(r=>r[k].marks);
   assert(marks.every(m=>m.length===1||m.length===5));
   const crossed=m=>m.force*m.forward>0;
   const record={group,k,starts:marks.filter(m=>m[0].force).length,
      reversed:marks.filter(m=>m.some(crossed)).length,
      reversedTicks:[0,1,2,3,4].map(i=>marks.filter(m=>m[i]&&crossed(m[i])).length),
      dead:marks.filter(m=>m.some(p=>p.force&&Math.abs(p.forward)<=.015)).length,
      example:marks.find(m=>m.some(crossed))};
   if(k==='acc'){
     const biased=marks.map(m=>m[0].value+.005*32*9.81*.02);
     record.biasedStarts=biased.filter(v=>Math.abs(v)>.015).length;
     record.biasedWrongSign=biased.filter((v,i)=>Math.abs(v)>.015&&v*marks[i][0].forward<0).length;
   }
   results.push(record);
   console.log({...record,example:undefined});
 }
}
require('node:fs').writeFileSync(process.argv[2],JSON.stringify(results,null,2),{flag:'wx'});
