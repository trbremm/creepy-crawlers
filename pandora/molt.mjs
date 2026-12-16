import {readFileSync} from 'node:fs';
import {deepStrictEqual,ok} from 'node:assert';
import net from 'node:net';
import {childhood} from '../docs/frankenbolt/habitat.mjs';
import {moltingHome,assay,lesson,encounter} from '../docs/frankenbolt/molt.mjs';
import {sense} from '../docs/frankenbolt/tissue.mjs';

let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('Offline');};
const {board,parents,resume}=JSON.parse(readFileSync(0,'utf8'));
const checkpoints={},rows=[];
function test(seed,saved){
  const distances=(quiet,clear)=>[0,1,2,3].map(room=>assay(board,seed,saved,room,quiet,clear));
  return {noisy:distances(false,false),quiet:distances(true,false),ordinary:distances(false,true)};
}
function continueBrain(saved){
  const h=moltingHome(board,701,saved);
  const commands=[];
  for(let t=0;t<40;t++){
    const s=h.brain;
    while(s.activity.length<h.board.geometry.xyz.length)s.activity.push(0);
    commands.push(sense(h.board,s,{light:t%10<6?60:20,velocity:[0,0],acceleration:[0,0]}));
  }
  return {commands,brain:h.brain};
}
function run(seed,parent,mode,label){
  const h=moltingHome(board,seed,{brain:parent},mode), plan=lesson(seed), target={};
  const row={seed,label,mode,initial:test(seed,h.save())};
  for(let t=0;t<1984;t++){
    encounter(h,plan(t,t>=992),target);
    if(t===991)row.brief=test(seed,h.save());
  }
  row.final=test(seed,h.save());
  row.effort=h.brain.cost-parent.cost;
  row.sites=h.board.geometry.xyz.length;
  row.bonds=h.board.bonds.length;
  row.newMemory=h.brain.rest.slice(board.bonds.length);
  const event=h.event;
  if(event){
    const {before,after,...change}=event;
    row.change=change;
    if(mode!=='clear'){
      const retained=structuredClone(after);
      for(const name of ['rest','strain','tag'])deepStrictEqual(retained[name].splice(-2),[0,0]);
      deepStrictEqual(before,retained);
      row.inheritedIntact=true;
    }
    row.before=test(seed,{brain:before});
    row.after=test(seed,{brain:after,event});
    if(mode==='local')deepStrictEqual(row.after,row.before);
  }
  if(seed===701&&mode==='local')checkpoints[label]=h.save();
  rows.push(row);
}
if(resume){
  console.log(JSON.stringify(continueBrain(resume)));
}else{
  for(const [label,parent] of Object.entries(parents)){
    for(const mode of ['local','fixed','clear','displaced','immediate'])run(701,parent,mode,label);
  }
  for(let seed=801;seed<=816;seed++){
    const initial=childhood(board,seed,true).brain;
    for(const mode of ['local','fixed','clear','displaced','immediate'])run(seed,initial,mode,'paired');
  }
  const scores={};
  for(const mode of ['local','fixed','clear','displaced','immediate']){
    const group=rows.filter(r=>r.seed!==701&&r.mode===mode);
    const count=(stage,key)=>group.flatMap(r=>r[stage]?.[key]??[]).filter(v=>v>=.11).length;
    const flips=(stage,up)=>group.reduce((n,r)=>n+r.initial.noisy.filter((v,i)=>
      (v<.11)===up&&(r[stage].noisy[i]<.11)!==up).length,0);
    scores[mode]={events:group.filter(r=>r.change).length,initial:count('initial','noisy'),
      before:count('before','noisy'),after:count('after','noisy'),brief:count('brief','noisy'),
      final:count('final','noisy'),lost:flips('final',false),gained:flips('final',true),
      ordinary:count('final','ordinary'),quiet:count('final','quiet'),
      active:group.filter(r=>r.newMemory.some(v=>v>0)).length};
  }
  const saved=checkpoints.paired;
  const restart=continueBrain(saved);
  // Remove only the two new learned lengths, keep all old values and the new anatomy.
  const cut=structuredClone(saved);
  if(cut.event)cut.brain.rest.fill(0,board.bonds.length);
  const contribution=continueBrain(cut).commands.some((a,i)=>a.speed!==restart.commands[i].speed);
  ok(attempts===0);
  console.log(JSON.stringify({rows,scores,checkpoints,restart,contribution,attempts}));
}

