'use strict';
// Compile Smol's two [receptor, quarter-turn] pairs directly into #92 modules.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const {founder,moves,scenes,run} = require('../../volumes/sex_predator.cjs');
const root = path.resolve(process.argv[3] || path.join(__dirname,'scribe1'));
const read = f => JSON.parse(fs.readFileSync(path.join(root,f)));
const save = (f,data) => fs.writeFileSync(path.join(root,f),JSON.stringify(data)+'\n',{flag:'wx'});
const basis = [11,29].map(id=>founder(id)[0]);
function compile(genes) {
  return genes.map(([sensor,q])=>{
    const b=basis[sensor];
    return {...b,hunt:Boolean(sensor),heads:b.heads.map(h=>({...h,angle:h.angle+q*Math.PI/2}))};
  });
}
function same(a,b) {return Math.hypot(a[0]-b[0],a[1]-b[1])<1e-8;}
function check(g,goal) {
  let correct=0;
  for(const [i,[sensor,q]] of goal.entries()){
    const m=moves([g[i]]);
    for(let j=0;j<9;j++){
      if(j===4)continue;
      let x=j%3-1,y=Math.floor(j/3)-1;
      for(let k=0;k<q;k++) [x,y]=[-y,x];
      const [u,v]=m[sensor?36+j:9*j+4];
      correct+=Number(u*x+v*y>1e-9);
    }
  }
  return correct;
}
const worlds=scenes(970099,32,true);
function live(m){
  let meals=0,alive=0;
  for(const s of worlds){
    const r=run(m,s);
    meals+=r.n;alive+=r.alive;
  }
  return {meals,alive};
}
function hatch(){
  const children=read('children.json');
  const results=[];
  for(const child of children){
    const {id,g}=child;
    const m=moves(g);
    results.push({id,...live(m)});
  }
  console.table(results);
}
function orderProbe(){
  const rows=read('writes.json').filter(r=>r.case[0]>=2);
  const match=(r,s)=>r.case.every((x,i)=>i===1?x!==s.case[i]:x===s.case[i]);
  for(const which of ['first','original','last']){
    let held=0,grid=0,tables=0;
    for(const r of rows){
      const other=rows.find(s=>match(r,s)).written.matched;
      const p=r.written.matched;
      const genes=which==='first'?[p[0],other[0]]:which==='last'?[other[1],p[1]]:p;
      const hit=JSON.stringify(genes)===JSON.stringify(r.goal);
      grid+=Number(hit);
      if((r.case[2]^r.case[3])!==1)continue;
      held+=Number(hit);
      const ref=moves(compile(r.goal));
      tables+=Number(moves(compile(genes)).every((v,i)=>same(v,ref[i])));
    }
    console.log(which,{held,grid,tables});
  }
}
function test(){
  const rows=read('writes.json').filter(({case:[s,o,f,h]})=>s>=2 && (f^h)===1);
  const report={};
  for(const mode of Object.keys(rows[0].written)){
    let isolated=0, joint=0, episodes=0, perfect=0;
    for(const {goal,written} of rows){
      const g=compile(written[mode]), teacher=compile(goal);
      assert.equal(check(teacher,goal),16);
      isolated+=check(g,goal);
      const m=moves(g), ref=moves(teacher);
      const hits=m.filter((a,j)=>same(a,ref[j])).length;
      joint+=hits;perfect+=Number(hits===81);
      for(const s of worlds){
        const a=[],b=[];
        run(m,s,false,'live',a);run(ref,s,false,'live',b);
        episodes+=Number(a.length===b.length && a.every((r,i)=>same([r.x,r.y],[b[i].x,b[i].y])));
      }
    }
    report[mode]={isolated,joint,perfect,episodes};
  }
  console.table(report);
  const pair=rows.filter(({case:[s,o,f,h]})=>s===3 && f===0 && h===1);
  const [a,b]=pair.map(r=>moves(compile(r.written.matched)));
  const traces=[[],[]];
  run(a,worlds[0],false,'live',traces[0]);run(b,worlds[0],false,'live',traces[1]);
  console.log('Same scene, reversed clause order',traces.map(t=>t[0]));
}
switch(process.argv[2]){
  case 'order': orderProbe();break;
  case 'write': {
    const rows=read('writes.json').filter(({case:[s,o,f,h]})=>s>=2 && (f^h)===1);
    save('children.json',rows.map(r=>({id:r.case.join(''),request:r.request,
      genes:r.written.matched,g:compile(r.written.matched)})));
    break;
  }
  case 'hatch': hatch();break;
  case 'custom': {
    const {request,genes}=read('request.json');
    save('children.json',[{id:'custom',request,genes,g:compile(genes)}]);
    break;
  }
  default:test();
}

