'use strict';
// Controlled interventions on #98 digital food tissue. The diagnostic
// readout sees only the recorded responses, never the genome.
const fs=require('node:fs');
const {develop,signal,fields,N,T}=require('../../volumes/genome_colonies.cjs');
const {moves,run,scenes}=require('../../volumes/sex_predator.cjs');
const {mode,parents,choices,step=.16,liveSeed=99099}=require.main===module?JSON.parse(fs.readFileSync(0,'utf8')):{};
const probe=scenes(99001,8,true),fresh=scenes(liveSeed,32,true);
const axes=[['bud','stride',1.28,.26],['copy','distance',1.7,.6],
            ['dock','reach',2,.6],['fire','gain',3.4,2.4]];
const cues=[[1,0],[0,1],[1,1],[1,-1]];
function edit(g,j,size=.16){
  const [k,f,lo,span]=axes[j>>1],b=g[0],z=b.net[k];
  const value=Math.min(lo+span,Math.max(lo,z[f]+(j%2?1:-1)*size*span));
  return [{...b,net:{...b.net,[k]:{...z,[f]:value}}},g[1]];
}
function activity(g){
  const net=develop(g[0].net);
  const a=new Float64Array(cues.length*N*T);
  cues.forEach((c,i)=>{
    const record={};
    signal(net,c,{points:fields,amp:[1,1]},{record});
    a.set(record.history,i*N*T);
  });
  return a;
}
function behavior(g,ws){
  const m=moves(g);
  return {motor:m.filter((_,j)=>j%9===4).flat(),food:ws.map(s=>run(m,s,true).n)};
}
function loss(a,b){
  let sum=0;
  for(let i=0;i<a.length;i++)sum+=(a[i]-b[i])**2;
  return sum/a.length;
}
const ids=Array.from({length:8},(_,j)=>j);
if(require.main!==module){
  module.exports={edit,activity};
}else if(mode==='read'){
  const traces=parents.map(g=>Array.from(activity(g)));
  process.stdout.write(JSON.stringify(traces));
}else if(mode==='apply'){
  process.stdout.write(JSON.stringify(edit(parents[0],choices)));
}else if(mode==='evaluate'){
  const output=parents.map((g,i)=>{
    const base=behavior(g,fresh);
    const trials=ids.map(j=>{
      const changed=edit(g,j,step),original=behavior(changed,fresh);
      const picks=new Set(choices.map(c=>c[i*8+j]));
      const corrected={};
      for(const k of picks)corrected[k]=behavior(edit(changed,k),fresh);
      return {original,corrected};
    });
    return {base,trials};
  });
  process.stdout.write(JSON.stringify(output));
}else{
  const width=4*T*N+18+1+8;
  const data=new Float64Array(parents.length*9*width);
  parents.forEach((g,i)=>{
    const ref=activity(g);
    for(const j of [-1,...ids]){
      const b=j<0?g:edit(g,j,step),a=j<0?ref:activity(b);
      const {motor,food}=behavior(b,probe);
      const offset=(i*9+j+1)*width;
      data.set(a,offset);
      data.set(motor,offset+a.length);
      data[offset+a.length+18]=food.reduce((x,y)=>x+y,0);
      if(mode==='train'&&j>=0){
        for(const k of ids)data[offset+a.length+19+k]=loss(ref,activity(edit(b,k)));
      }
    }
  });
  process.stdout.write(Buffer.from(data.buffer));
}



