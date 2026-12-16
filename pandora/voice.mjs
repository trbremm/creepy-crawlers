import {develop as organ} from '../volumes/voice.mjs';
import {develop as spark} from '../volumes/effort.mjs';
import {develop as yang} from '../volumes/yang.mjs';
import {encode,command} from './prism_arena.mjs';
import {trial} from './partner_link.mjs';

const symbol=o=>encode(o.actions.ir)?.[0]??null;
const difference=(a,b)=>a.some((x,i)=>x!==b[i]);
const compare=()=>({symbol:0,drive:0,led:0,first:null});
function count(c,a,b,k){
  if(symbol(a)!==symbol(b)){
    c.symbol++;
    c.first??={tick:k,live:symbol(a),fork:symbol(b)};
  }
  if(difference(command(a),command(b)))c.drive++;
  if(difference(a.actions.front,b.actions.front))c.led++;
}

export function study(grow,boards,seed){
  const paths=['live','mute','constant','ledOff'];
  const build=(board,saved,legacy=false)=>{
    const founder=board.aster?yang:spark;
    return grow(board,saved,legacy?founder:(b,s)=>organ(b,s,founder));
  };
  const reports=boards.map(()=>Object.fromEntries(
    ['mute','constant','ledOff','elastic','noCopy','parentConstant','split'].map(k=>[k,compare()])));
  const last=[],trace=[],history=[[],[]];
  let serial=0;
  function observe(board){
    const i=serial%2,path=paths[Math.floor(serial++/2)];
    const brain=build(board),counts=reports[i];
    const make=()=>build(board);
    const forks=path==='live'?{
      elastic:make(),noCopy:make(),split:make(),splitConstant:make(),
      parent:build(board,undefined,true),parentConstant:build(board,undefined,true)}:null;
    let k=0;
    return {save:brain.save,sense(p,cut){
      const o=brain.sense(p,cut);
      if(path==='live'){
        last[i]=o;
        const ports={...p.ports};
        if(ports.message)ports.message=[3];
        const constant={...p,ports};
        const split=forks.split.sense(p,{...cut,split:true});
        const splitOther=forks.splitConstant.sense(constant,{...cut,split:true});
        if(JSON.stringify(split)!==JSON.stringify(splitOther))throw Error('ear bypass');
        count(counts.split,o,split,k);
        count(counts.elastic,o,forks.elastic.sense(p,{...cut,noWrite:true}),k);
        count(counts.noCopy,o,forks.noCopy.sense(p,{...cut,noCopy:true}),k);
        count(counts.parentConstant,forks.parent.sense(p,cut),
              forks.parentConstant.sense(constant,cut),k);
        history[i].push(symbol(o));
        if(seed===1701){
          const s=brain.save().voice;
          (trace[k]??=[]).push({x:s.x.map(x=>+x.toFixed(5)),strain:o.voice,
            load:Math.max(...s.load),byte:o.actions.ir[0],rx:p.ports.message?.[0]??null,
            own:p.ports.applied_ir?.[0]??null,tx:symbol(o)});
        }
      }else count(counts[path],last[i],o,k);
      k++;
      return o;
    }};
  }
  const live=trial(observe,boards,seed);
  if(serial!==8)throw Error('arena controls changed');
  const again=trial(build,boards,seed,true);
  if(live.final!==again.final||live.trace!==again.trace)throw Error('restart mismatch');
  for(const [i,h] of history.entries()){
    if(h.length!==180||live.changed.constant[i]!==reports[i].constant.drive)
      throw Error('control mismatch');
    reports[i].alphabet=Array.from({length:9},(_,j)=>h.filter(c=>c===(j===8?null:j)).length);
  }
  return {seed,final:live.final,hash:live.trace,reports,trace,rows:live.rows};
}
