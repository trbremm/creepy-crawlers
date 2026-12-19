// Repeat the same archived actuator vector at different contact ages.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));

// mj_step leaves the contact list of the solve, before integration.
// Check its phase against the explicit mj_forward at each frame boundary.
function trace(sea,bits,simulate,tipBits=null){
  const mj=sea.mj;
  sea.mj=Object.create(mj);
  Object.defineProperty(sea.mj,'mj_step',{value:(m,d)=>{
    mj.mj_step(m,d);
    let hit=false,tip=false;
    for(let n=0;n<d.ncon;n++){
      const c=d.contact.get(n);
      const g=[...c.geom];
      if(g.includes(65)){
        hit=true;
        if(m.geom_bodyid[g.find(x=>x!==65)]===sea.ids[1][7])tip=true;
      }
      c.delete?.();
    }
    bits.push(Number(hit));
    if(tipBits)tipBits.push(Number(tip));
  }});
  try{return simulate();}
  finally{sea.mj=mj;}
}

export function run({id,sea,folder,trial,fresh=false,clock=false,bit=false}){
  assert.equal(id,1);
  const host=read('kraken/results/omission-v1/start1.json');
  const [{rows,pair}]=read(folder+'/wave.json');
  const {state}=rows.find(r=>r.state&&r.recipient===0&&r.answer===1);
  const windows=read(folder+'/windows1.json');
  const motors=read(folder+'/motor1.json');
  const output=[];
  const baseline=bit?read(folder+'/clock1.json'):null;
  const shifts=clock?[-.0001,0,.0001]:fresh?[-.01,-.005,-.001,-.0001,.0001,.001,.005,.01]:[0];
  for(const shift of shifts)
  for(const onset of fresh?[112]:[112,114,116]){
    const angle=1.14+shift;
    const refs=windows.filter(r=>r.onset===onset&&r.answer===1);
    if(fresh){
      const school=structuredClone(host);
      school.energy=1;
      school.plasticity=sea.plasticity;
      school.lobes[0].grove={p:state.slice(),terminal:0};
      const approach=[];
      const {at,first,frames}=trace(sea,approach,()=>trial(null,onset-1,{school,pair,clearance:true,
        cut:{lock:true,blindGrove:true},angle,r:1.53,onsets:[],audit:true,film:true,window:110}));
      const tape=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1])).join('');
      output.push({shift,at,first,tape,mode:'off',
        approach:clock?approach.slice(onset*10).join(''):undefined});
      if(first!==-1||at<1||at+25>110||tape.slice(at,at+3)!=='111')continue;
      refs[0]={at,first};
    }
    const {at,first}=refs[0];
    assert.equal(first,-1);
    const donors=motors.filter(r=>r.onset===onset&&r.arm===null);
    assert.deepEqual(donors.map(r=>r.exposed),[0,1]);
    for(const age of bit?[5-at]:clock?[5-at,6-at,7-at]:[1,2,3]){
      const tick=at+age;
      let prefix;
      let control;
      for(const mode of bit?['fixedTip','inward','tip']:clock?['fixedTip']:fresh?['fixedOff','fixedTip']:['off','pulse','fixedOff','fixedPulse','fixedTip']){
        const school=structuredClone(host);
        school.energy=1;
        school.plasticity=sea.plasticity;
        school.lobes[0].grove={p:state.slice(),terminal:0};
        const before=[],touch=[],sensory=[],tipBits=[];
        let original,tip,applied,expected,missed=false;
        const commands=[];

        function observe(body,t){
          if(clock&&t>=0)sensory.push(body.last.touch[1][7]);
          if(bit&&t===5){
            const step=body.brain.step;
            body.brain.step=function(s){
              this.step=step;
              missed=!sensory[5]&&!s.touch[1][7]&&tipBits.slice(-10).includes(1);
              if(missed&&mode!=='fixedTip'){
                s=structuredClone(s);
                s.touch[1][mode==='tip'?7:6]=1;
              }
              return step.call(this,s);
            };
          }
          if(bit&&t>=6&&t<16)commands.push([...body.d.ctrl]);
          if(t<tick)before.push([...body.d.qpos,...body.d.qvel,...body.d.ctrl]);
          body.brain.cut.blindGrove=!(mode==='pulse'&&t===tick-1);
          if(t===tick-1){
            for(let n=0;n<body.d.ncon;n++){
              const c=body.d.contact.get(n);
              const g=[...c.geom],distance=c.dist;
              c.delete?.();
              if(!g.includes(65))continue;
              const b=body.m.geom_bodyid[g.find(x=>x!==65)];
              body.ids.forEach((v,i)=>{if(v.includes(b))touch.push([i,v.indexOf(b),distance]);});
            }
            if(!fresh)assert(touch.length);
            original=body.brain.step;
            body.brain.step=function(s){
              this.step=original;
              const live=original.call(this,s);
              tip=live.suck[1][7];
              const cmd=bit||mode.startsWith('fixed')?
                structuredClone(donors[Number(mode==='fixedPulse')].request):live;
              if(bit||mode==='fixedTip')cmd.suck[1][7]=donors[1].request.suck[1][7];
              expected=cmd.torque.flatMap((v,i)=>[...v,...cmd.suck[i]]);
              return cmd;
            };
          }
          if(t===tick){
            assert.equal(body.power,1);
            assert.deepEqual([...body.d.ctrl],expected);
            applied=body.d.ctrl[31];
          }
        }
        const bits=[];
        const {frames,at:start}=trace(sea,bits,()=>trial(null,onset-1,{school,pair,clearance:true,
          cut:{lock:true,blindGrove:true},angle,r:1.53,onsets:[],audit:true,
          film:true,window:110,observe}),clock?tipBits:null);
        assert.equal(sea.brain.step,original);
        if(!clock||age>0)assert.equal(at,start);
        prefix??=before;
        assert.deepEqual(before,prefix);
        const tape=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1])).join('');
        if(mode==='off'||mode==='pulse'){
          const ticks=mode==='off'?[]:[age];
          assert.equal(tape,refs.find(r=>String(r.ticks)===String(ticks)).tape);
        }
        if(!fresh&&age===3&&mode.startsWith('fixed')){
          const ref=mode==='fixedOff'?donors[0]:motors.find(r=>r.onset===onset&&
            r.arm===(mode==='fixedTip'?'tip':'all')&&!r.exposed);
          assert.equal(tape,ref.tape);
        }
        const hits=[...tape.slice(at)].map(h=>Number(h)&1);
        assert.equal(bits.length,frames.length*10);
        const solves=bits.slice((onset+at+1)*10);
        for(let i=0;i<solves.length;i+=10)assert.equal(solves[i],hits[i/10]);
        if(clock){
          const approach=output.find(r=>r.mode==='off'&&r.shift===shift).approach;
          const pre=bits.slice(onset*10,(onset+tick)*10).join('');
          assert.equal(pre,approach.slice(0,pre.length));
          if(bit){
            const ref=baseline.find(r=>r.shift===shift&&r.tick===5);
            assert.equal(tipBits.slice(onset*10,onset*10+60).join(''),ref.tipSolves.slice(0,60));
            if(mode==='fixedTip'||!missed)assert.equal(tape,ref.tape);
            control??=commands;
            const delta=commands.map((v,i)=>v.map((x,j)=>x-control[i][j]));
            if(!missed)assert.deepEqual(commands,control);
            output.push({shift,mode,missed,tape,delta});
            continue;
          }
          output.push({shift,at,start,tick,mode,tape,sensory:sensory.join(''),tipSolves:tipBits.slice(onset*10).join(''),solves:bits.slice(onset*10).join('')});
          continue;
        }
        output.push({shift:fresh?shift:undefined,solves:solves.join(''),onset,age,mode,tip,applied,touch,at,tape,breakNow:!hits[age],
          hold:hits.includes(0)?hits.indexOf(0):hits.length});
      }
    }
  }
  writeFileSync(folder+(bit?'/bit1.json':clock?'/clock1.json':fresh?'/angles1.json':'/mechanics1.json'),JSON.stringify(output)+'\n');
}
