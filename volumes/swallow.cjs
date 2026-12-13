// A food item carries an inert digital program. No live donor or source file is
// used by the hatch command. Run from the repository root, see #94 notebook.
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {scenes,moves,run,founder}=require('./sex_predator.cjs');
const save=(path,x)=>fs.writeFileSync(path,JSON.stringify(x)+'\n',{flag:'wx'});
const read=path=>JSON.parse(fs.readFileSync(path));
const clone=x=>JSON.parse(JSON.stringify(x));
const masks=[0,1,2,3],weights=[1,.5,2];
const testWorlds=()=>scenes(940099,96,true);
function eat(host,packet,scene){
  const trace=[];
  run(moves([host]),scene,true,'live',trace);
  const event=trace.find(z=>z.ate);
  return {host,contact:event?.t,bank:event&&packet?clone(packet):[]};
}
function inherit(parent,mask,weight){
  const cargo=parent.bank.filter((_,k)=>mask&(1<<k));
  return clone({host:parent.host,cargo,mask,weight});
}
function body(child){
  const {host,cargo,weight}=child;
  return [host,...cargo.map(b=>({...b,gain:b.gain*weight}))];
}
function summarize(g,ws,mode='live'){
  const m=moves(g);
  assert(m.every(([x,y])=>Math.hypot(x,y)<=.420000001));
  let safe=0,food=0,alive=0,fed=0;
  for(const s of ws){
    safe+=run(m,s,true).n;
    const a=run(m,s,false,mode);
    food+=a.n;alive+=a.alive;fed+=Number(a.alive&&a.n>0);
  }
  return {safe,food,alive,fed,score:safe+food+4*alive};
}
function acquire(id,d){
  const host=founder(id)[0],site=scenes(940000,1,false)[0];
  const parent=eat(host,d.g,site),empty=eat(host,null,site);
  assert.equal(parent.contact,empty.contact);assert.equal(empty.bank.length,0);
  assert.deepEqual(parent.bank,d.g);assert.notEqual(parent.bank[0],d.g[0]);
  const miss=eat(host,d.g,{w:[[100,100]]});
  assert.equal(miss.bank.length,0);
  return {id:id+'/'+d.id+'-'+d.start+(d.sex?'s':'c'),parent};
}
function families(){
  const donors=require('./results/sex_predator_redraw.json').lines.filter(l=>l.independent);
  assert.equal(donors.length,12);
  return [11,29].flatMap(h=>donors.map(d=>acquire(h,d)));
}
function screen({id,parent},ws){
  const scores=[];
  for(const mask of masks)for(const weight of mask?weights:[1]){
    const child=inherit(parent,mask,weight);
    scores.push({mask,weight,...summarize(body(child),ws)});
  }
  const count=m=>(m&1)+(m>>1);
  scores.sort((a,b)=>b.score-a.score||count(a.mask)-count(b.mask)||
    Math.abs(Math.log2(a.weight))-Math.abs(Math.log2(b.weight)));
  const {mask,weight}=scores[0];
  return {id,contact:parent.contact,scores,child:inherit(parent,mask,weight)};
}
function hatch({id,child},ws){
  const g=body(child),host=[g[0]],zero=summarize(host,ws);
  const flip=[{...g[0],gain:-g[0].gain},...g.slice(1)];
  const live=summarize(g,ws),noHost=summarize(g.slice(1),ws);
  const cuts=g.slice(1).map((_,i)=>summarize(g.filter((_,j)=>j!==i+1),ws));
  const blind=summarize(g,ws,'blind'),reverse=summarize(g,ws,'reverse');
  const flipHost=summarize(flip,ws);
  const works=live.safe>=.95*zero.safe&&live.fed>zero.fed&&live.safe>noHost.safe&&live.alive>zero.alive;
  return {id,roles:g.slice(1).map(b=>b.hunt?'danger':'food'),weight:child.weight,
    live,zero,noHost,cuts,blind,reverse,flipHost,works,
    directional:works&&flipHost.safe<live.safe&&reverse.alive<live.alive};
}
function compare({id,parent},frozen,ws){
  const {mask,weight}=frozen.child;
  assert.deepEqual(inherit(parent,mask,weight),frozen.child);
  const at=w=>masks.map(m=>summarize(body(inherit(parent,m,w)),ws));
  return {id,replacement:summarize(parent.bank,ws),raw:at(1),sameWeight:at(weight),
    dangerSlot:parent.bank.findIndex(b=>b.hunt)};
}
function replay(child,s){
  const g=body(child),a=[],b=[];
  const live=run(moves(g),s,false,'live',a);
  const bare=run(moves([g[0]]),s,false,'live',b);
  const t=a.findIndex((z,i)=>b[i]&&(z.u!==b[i].u||z.v!==b[i].v));
  return {live,bare,t,action:a[t],host:b[t],caught:b.at(-1).dead?b.at(-1).t:null,
    meals:a.filter(z=>z.ate).map(z=>z.t)};
}
const [cmd,input,output,world]=process.argv.slice(2);
if(cmd==='screen'){
  const ws=scenes(940001,24,false),rows=families().map(p=>screen(p,ws));
  save(input,rows);
  console.table(rows.map(({id,contact,child:c})=>({id,contact,mask:c.mask,weight:c.weight,
    cargo:c.cargo.map(b=>b.hunt?'D':'F').join('')})));
}
if(cmd==='hatch'){
  const ws=testWorlds(),rows=read(input).map(p=>hatch(p,ws));
  save(output,rows);
  console.table(rows.map(a=>({id:a.id,cargo:a.roles.join('+'),safe:a.live.safe,alive:a.live.alive,
    fed:a.live.fed,hostCut:a.noHost.safe,works:a.works,direction:a.directional})));
}
if(cmd==='controls'){
  const ws=testWorlds(),frozen=read(input);
  save(output,families().map(p=>compare(p,frozen.find(f=>f.id===p.id),ws)));
}
if(cmd==='watch'){
  const {child}=read(input).find(p=>p.id===output);
  console.log(replay(child,testWorlds()[Number(world)]));
}
