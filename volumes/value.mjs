import {tissue} from './voice.mjs';

// Each later echo teaches the cost of reusing an earlier answer.
// No examiner labels, hidden settings or ground-truth fault identity.
export function school(g,streams){
  const cells=Array.from({length:2},()=>g.bins.concat(Infinity).map(()=>[1,2]));
  for(const rows of streams){
    for(let i=0;i<rows.length;i++){
      const [t,y]=rows[i];
      for(const [u,z] of rows.slice(i+1)){
        if(u<=t)continue;
        const c=cells[+y][bin(g,u-t)];
        c[0]+=+(y!==z);c[1]++;
      }
    }
  }
  return cells;
}
function bin(g,age){return g.bins.filter(n=>age>=n).length;}

// Three isolated axial contacts of a Voice leaf compete for one port.
// The transmitted displacement is measured after two mechanical steps.
export function develop({value:g,leaf},cells,saved){
  const s=structuredClone(saved??{left:g.budget,last:null,age:0,pending:false});
  const field=tissue({...leaf,ports:[]});
  const sites=[0,3,6].map(k=>leaf.inputs[k]);
  const outputs=sites.map(i=>i+25);
  function losses(doubt){
    const row=s.last===null?[1,2]:cells[+s.last][bin(g,s.age)];
    return [(s.left===null||s.left>0)&&!s.pending?g.cost:1,Math.min(1,row[0]/row[1]+doubt),g.unknown];
  }
  function pressure(doubt=0,returning){
    const loss=losses(doubt);
    field.pulse(sites,loss.map((l,i)=>1-l+(returning?.[i]??0)),outputs);
    field.step({});
    const drive=field.displacement(outputs);
    return {drive,loss};
  }
  function choose(doubt=0,returning){
    const {drive,loss}=pressure(doubt,returning);
    const i=drive.indexOf(Math.max(...drive));
    return {action:['ask','reuse','wait'][i],loss,drive,answer:s.last,left:s.left};
  }
  function spend(){
    if(s.left===0||s.pending)throw Error('movement unavailable');
    if(s.left!==null)s.left--;
    s.pending=true;
  }
  function hear(answer){
    if(!s.pending)throw Error('no pending question');
    s.pending=false;
    if(answer!==null){s.last=answer;s.age=0;}
  }
  return {pressure,choose,spend,hear,discard:()=>{s.pending=false;},tick:()=>s.age++,save:()=>structuredClone(s)};
}
