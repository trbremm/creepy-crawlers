import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
const read=name=>readFileSync(new URL("../docs/tm/"+name,import.meta.url),"utf8");
const source=read("index.html").split("<script>")[1].split("/* ---------------- page */")[0];
// Use the actual browser head. Supply an immutable symbol strip and no tick oracle.
const seek=runInNewContext(read("weights.js")+source+`
(bits,scratch)=>{
  const n=bits.length;
  const symbols=[BLK,BLK,...bits.slice().reverse(),BLK,BLK];
  const hot=(s,n)=>Array.from({length:n},(_,i)=>Number(i===s));
  const machine=new RibbonMachine(n),head=machine.headv;
  const tp=()=>scratch?machine.tapeProbs():symbols.map(s=>hot(s,3));
  if(scratch)machine.tape.settle(symbols.map(s=>[1,...hot(s,3)]),S,0);
  head.reset();
  head.settle(tp().map((p,i)=>[...p,0,1,...hot(i===n+1?HC:0,4)]),S,0);
  const trace=[];
  for(let tick=0;tick<=n;tick++){
    const active=head.out().map((v,i)=>[i,argmax(v.slice(0,4))]).filter(v=>v[1]);
    if(tick&&(active.length!==1||active[0][1]!==HC))break;
    const address=tick?n+1-active[0][0]:0;
    trace.push(address);
    for(const phase of [0,1])for(let k=0;k<S;k++){
      const ho=machine.headOut();
      head.settle(tp().map(p=>[...p,1-phase,phase,0,0,0,0]),1,0);
      if(scratch)machine.tape.settle(ho.map(o=>[scratch==='hold'?0:o.we,...o.wv]),1,0);
    }
    const after=head.out().map(v=>argmax(v.slice(0,4))).filter(Boolean);
    if(after.length!==1)break;
    if(after[0]===HR)return {address,trace};
    if(after[0]===HH)return {address:-1,trace};
  }
  return {address:null,trace};
}`);
const rooms=[
  {name:"hall",novel:false,cheap:false},
  {name:"alcove",novel:true,cheap:false},
  {name:"dock",novel:false,cheap:true},
  {name:"window",novel:true,cheap:true}
];
for(const scratch of [false,"hold",true]){
  console.log({scratch});
  for(const relation of ["novel","cheap"]){
    const found=seek(rooms.map(r=>Number(!r[relation])),scratch);
    console.log(relation,found,rooms[found.address]?.name);
  }
  for(const n of [4,8,16]){
    const strips=Array.from({length:n===4?16:n+1},(_,m)=>
      Array.from({length:n},(_,i)=>n===4?(m>>i)&1:Number(m!==i)));
    const errors=[];
    for(const bits of strips){
      const found=seek(bits,scratch);
      if(found.address!==bits.indexOf(0))errors.push([bits.join(""),found]);
    }
    console.log(n,strips.length-errors.length,"/",strips.length,errors.slice(0,2));
  }
}
