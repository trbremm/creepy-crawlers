'use strict';
const fs = require('node:fs');
const make = require('../../docs/volume/rhythm.js');
const {analyze,parse} = require('../../docs/bolt/taps.js');
const assert = require('node:assert/strict');

// Only peak times cross the boundary. Never route a prediction to the motors.
function replay(p,rows,scale=5) {
  const tick=make(p);
  let prev=0;
  return analyze(rows).peaks.map(({t})=>{
    const out=tick({pulse:true,dt:(t-prev)/scale});
    prev=t;
    return {t,...out};
  });
}
if(process.argv[2]) {
  const rows=parse(fs.readFileSync(process.argv[2],'utf8'));
  for(const seed of [1,2,3]) console.table(replay(require('./rhythm_s'+seed+'.json'),rows));
  process.exit(0);
}

function fixture(hz,j,taps) {
  return Array.from({length:Math.ceil((taps.at(-1)||2)+.6)*hz},(_,i)=>{
    const t=(i+(j+.5)/100)/hz, row={t,x:0,y:0,z:1};
    row['xyz'[j%3]]+=.001*Math.sin(i*37)+Number(taps.some(x=>t>=x && t<x+.025));
    return row;
  });
}
function bolt(p,hz,scale) {
  const scores={};
  for(const [name,gaps,want] of [
    ['quiet',null,'quiet'],['single',[],'quiet'],['quick',[.32],'short'],['spaced',[.8],'long'],
    ['middle',[.55],'quiet'],['alternating',[.32,.8,.32],'on'],['grouped',[.32,.32,.8],'off']
  ]) {
    const taps=gaps?[1.2]:[];
    for(const g of gaps||[]) taps.push(taps.at(-1)+g);
    const calls={};
    let pass=0, complete=0, active=0, original=0;
    for(let j=0;j<100;j++) {
      const rows=fixture(hz,j,taps);
      const peaks=replay(p,rows,scale);
      const out=peaks.at(-1)||{short:0,long:0,alternating:0};
      const pair=out.short>=.8 && out.long<=.2?'short':
        out.long>=.8 && out.short<=.2?'long':
        Math.max(out.short,out.long)<=.2?'quiet':'uncertain';
      calls[pair]=(calls[pair]||0)+1;
      complete+=Number(peaks.length===taps.length);
      pass+=Number(want==='on'?out.alternating>=.8:want==='off'?out.alternating<=.2:want===pair);
      active+=Number(out.alternating>=.8);
      if(taps.length<=2) original+=Number(analyze(rows).goal===
        ({short:'follow',long:'stop',quiet:'listen'})[want]);
    }
    scores[name]={pass,complete,active,calls,original:taps.length<=2?original:null};
  }
  return scores;
}

const rotate=(s,i)=>s.slice(i)+s.slice(0,i);
function pulse(tick,c) { return tick({pulse:true,dt:c==='S'?.065:.135}).alternating; }
function switches(p,a,b) {
  const counts={};
  for(let i=0;i<a.length;i++) for(let j=0;j<b.length;j++) {
    const tick=make(p);
    tick({pulse:true,dt:0});
    for(const c of rotate(a,i).repeat(3)) pulse(tick,c);
    const trace=[...rotate(b,j).repeat(4)].map(c=>pulse(tick,c));
    const settle=trace.findLastIndex(x=>b==='SL'?x<.8:x>.2)+2;
    counts[settle]=(counts[settle]||0)+1;
    assert(tick({pulse:false,dt:.32}).alternating<=.2);
    for(const dt of [0,.065,.135]) assert(tick({pulse:true,dt}).alternating<=.2);
    assert(pulse(tick,'S')>=.8);
  }
  return counts;
}
function shuffles(p) {
  const traces={};
  for(let i=0;i<64;i++){
    const s=i.toString(2).padStart(6,'0').replaceAll('0','S').replaceAll('1','L');
    if(s.split('L').length!==4) continue;
    const tick=make(p);
    tick({pulse:true,dt:0});
    for(const c of s) pulse(tick,c);
    traces[s]=[...s].map(c=>pulse(tick,c)>=.8?1:0).join('');
  }
  return traces;
}
// Unit impulse travels on a circle. Observe its projection two events later.
function echo(s,l,lap,word) {
  let total=0;
  for(let j=0;j<word.length;j++) {
    let x=1,y=0;
    for(let k=0;k<2;k++){
      const angle=2*Math.PI*(word[(j+k)%word.length]==='S'?s:l)/lap;
      [x,y]=[x*Math.cos(angle)-y*Math.sin(angle),x*Math.sin(angle)+y*Math.cos(angle)];
    }
    total+=x;
  }
  return total/word.length;
}
const results={echo:[]};
for(const s of [48,65,83]) for(const l of [113,135,158]) for(const lap of [200,s+l])
  results.echo.push({s,l,lap,food:echo(s,l,lap,'SL'),decoy:echo(s,l,lap,'SSLL')});
for(const seed of [1,2,3]) {
  const p=require('./rhythm_s'+seed+'.json');
  const scaled={};
  for(const hz of [10,25,50,100]) scaled[hz]=bolt(p,hz,5);
  const sweep={};
  for(let ms=180;ms<=1100;ms+=10) {
    const tick=make(p);
    tick({pulse:true,dt:0});
    const {short,long}=tick({pulse:true,dt:ms/5000});
    sweep[ms]=short>=.8 && long<=.2?'S':long>=.8 && short<=.2?'L':'-';
  }
  const shuffle=shuffles(p);
  const off=switches(p,'SL','SSLL'),on=switches(p,'SSLL','SL');
  results[seed]={raw:bolt(p,100,1),scaled,sweep,shuffle,off,on};
  console.log(seed,off,on, Object.values(shuffle).filter(x=>x.includes('1')).length,
    Object.values(scaled[50]).map(x=>x.pass),Object.values(scaled[100]).map(x=>x.pass));
}
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(results,null,2));
