import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {recall} from '../volumes/spark_adaptive.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const rad=Math.PI/180;
function rng(seed){
  let x=seed;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
function command(o){
  return [Math.min(255,Math.round(o.speed*936)),Math.round(o.heading/rad)];
}
function sample(k,shade,tap,noise,v=[0,0],roll=[0,0]){
  return {t:k/10,light:shade?21.86:28.12,velocity:v,ports:{velocity:v,applied_roll:roll,
    speed:[Math.hypot(...v)],accelerometer:[.15*v[0],.15*v[1],1+noise+(tap?.22:0)]}};
}

// A held-out future with matching inputs across readouts. No teacher signals
// enter the sheet. Test both a stable relationship and a reversal.
export function school(board,seed,kind){
  const rand=rng(seed),packets=[],flash=[];
  let k=0;
  for(let n=0;n<16;n++){
    const length=32+Math.floor(rand()*10);
    const delay=kind==='irregular'?2+Math.floor(rand()*20):kind==='shift'&&n>=10?15:6;
    flash.push(k+2);
    for(let i=0;i<length;i++){
      const v=[rand()*.035,rand()*.035];
      packets.push(sample(k++,i>=2&&i<14,i===delay+2,.004*(rand()-.5),v));
    }
  }
  const split=flash[10]-2;
  const b=recall(board);
  for(const p of packets.slice(0,split))b.sense(p);
  const state=b.save(),runs={};
  for(const mode of ['none','uniform','priority']){
    const sheet=recall(board,state),ticks=sheet.dream(mode);
    const after=sheet.save();
    assert.deepEqual(after.mass,state.mass);
    assert.deepEqual(after.joint,state.joint);
    assert.deepEqual(after.trail,state.trail);
    assert.equal(after.ticks,state.ticks);
    if(mode!=='none'){
      assert.equal(ticks.length,board.recall.budget);
      assert.equal(sheet.dream(mode).length,0);
    }
    const loss=[0,0,0,0,0],vertical=[0,0,0,0,0];
    const short=recall(board,state);short.dream(mode);
    let last=null,count=0,zcount=0;
    for(const p of packets.slice(split)){
      const out=sheet.sense(p);
      out.short=short.sense(p,{shortOnly:true}).forecast;
      if(last)out.target.forEach((value,i)=>{
        if(value<0)return;
        const row=last.reads[i];
        const forecasts=[last.forecast[i],row[0],row[1],row[3],last.short[i]];
        forecasts.forEach((x,j)=>{
          loss[j]+=(value-x)**2;
          if(i===6)vertical[j]+=(value-x)**2;
        });
        count++;if(i===6)zcount++;
      });
      last=out;
    }
    runs[mode]={ticks,all:loss.map(x=>x/count),vertical:vertical.map(x=>x/zcount)};
  }
  return {seed,kind,runs};
}

export function probes(grow,board,state,k){
  function branch(mode,shade,cut={}){
    const b=grow(board,structuredClone(state)),ticks=b.dream(mode);
    const results=[];
    for(let i=0;i<11;i++){
      const o=b.sense(sample(k+i,shade,false,0),{freeze:true,...cut});
      results.push({z:o.forecast[6],cmd:command(o)});
    }
    return {ticks,results};
  }
  const awake=branch('none',true),rest=branch('priority',true),uniform=branch('uniform',true);
  const flat=branch('priority',false),amnesia=branch('priority',true,{delayMemory:true});
  const short=branch('priority',true,{shortOnly:true}),raw=branch('priority',true,{maximum:true});
  assert.equal(amnesia.results[5].z,0);
  const changed=other=>rest.results.filter(({cmd},i)=>cmd.some((v,j)=>v!==other.results[i].cmd[j])).length;
  return {awake,rest,uniform,flat:flat.results[5].z,short:short.results[5].z,
    raw:raw.results[5].z,changedVsAwake:changed(awake),changedVsUniform:changed(uniform),
    changedVsMaximum:changed(raw),changedVsMemoryCut:changed(amnesia)};
}

export function life(grow,q){
  const {board,seed,mode}=q,rand=rng(seed),body=grow(board);
  const tau=.15+.12*rand();
  const cut={fixedEffort:mode!=='adaptive',maximum:mode==='parent'};
  const rows=[],packets=[];
  let v=[0,0],roll=[0,0];
  for(let k=0;k<208;k++){
    const phase=(k-16)%24;
    const p=sample(k,k>=16&&phase<12,k>=16&&phase===6,.004*(rand()-.5),v,roll);
    if(k<48)packets.push(p);
    const out=body.sense(p,cut);
    const [requested,angle]=command(out);
    const applied=k<12?0:requested;
    const speed=applied/936,heading=angle*rad;
    const drag=k>=64&&k<136?7:0;
    rows.push({k,requested,allowed:k>=12,applied,angle,drag,speed:Math.hypot(...v),
      gain:out.effort.gain,base:out.effort.original,z:out.forecast[6]});
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    for(let j=0;j<20;j++)v=freeRollVelocity(v,{speed,heading},{...DEFAULT,motorTau:tau},drag);
  }
  function phase(a,b){
    const r=rows.slice(a,b);
    return {motor:mean(r.map(o=>o.applied)),speed:mean(r.map(o=>o.speed)),
      error:mean(r.map(o=>Math.abs(o.speed-board.body.drive))),gain:mean(r.map(o=>o.gain))};
  }
  const state=body.save(),result={mode,seed,pre:phase(32,64),drag:phase(88,136),
    recovery:phase(168,208),peak:Math.max(...rows.map(o=>o.requested)),
    hash:hash(rows),checkpoint:hash(state)};
  if(mode==='adaptive'){
    result.probe=probes(grow,board,state,rows.length);
    if(q.check){
      result.restart={state,k:rows.length};
      result.packets=packets;
    }
  }
  if(seed===2701)result.rows=rows;
  return result;
}
