import {createInterface} from 'node:readline';
import assert from 'node:assert/strict';
import net from 'node:net';
import {create} from '../volumes/fractal.mjs';
import {tissueFactory} from '../volumes/lobes.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const lines=createInterface({input:process.stdin})[Symbol.asyncIterator]();
async function receive(){return JSON.parse((await lines.next()).value);}
const {board,rows,physical}=await receive();
const period=board.tree.period,D=board.volume.body.drive;
const build=tissueFactory(board.volume), live=build();
const brain=physical?create(board):null;
const trials=[],runs=[],pulses=[];
let pending=null;
function sample(tissue,row,spectra){
  const modes=spectra?{spectra,orders:board.overlap.orders,scale:board.overlap.scale,
    gain:board.feedback/board.acceleration_scale}:null;
  return tissue.sample(row.proposal.map(x=>x*(1/D)),row.feedback,modes).map(x=>x*D);
}
function offset([past,future]){
  const [[x,y],[a,b],[c,d]]=past;
  return [[[x,y],[-b,a],[-c,-d]],future];
}
for(const [t,row] of rows.entries()){
  if(physical){
    row.spectra=pending;
    Object.assign(row,brain.sense(row.acceleration,pending?{spectra:pending}:null,row.dt));
    const {roots}=brain.commit(row.delivered,t>0&&t%period===0);
    pending=null;
    if(roots&&t+1<rows.length){
      console.log(JSON.stringify({t,roots}));
      pending=await receive();
      pulses.push({t,spectra:pending});
    }
  }
  if(row.spectra){
    const state=live.save(),trial={t,trace:[]};
    trials.push(trial);
    runs.push({trial,arms:{shift:build(state),restored:build(JSON.parse(JSON.stringify(state)))}});
  }
  const base=sample(live,row,row.spectra);
  assert.deepEqual(base,row.request);
  for(const run of runs){
    const {trial,arms}=run,lag=t-trial.t;
    if(lag>=100)continue;
    const frame={};
    for(const [name,copy] of Object.entries(arms)){
      const result=sample(copy,row,lag===0&&name==='shift'?offset(row.spectra):row.spectra);
      if(name==='restored')assert.deepEqual(result,base);
      frame[name]=result.map((v,i)=>v-base[i]);
    }
    trial.trace.push(frame);
    if(lag===3){
      const a=live.save(),b=arms.shift.save();
      for(const [name,fields] of Object.entries({activity:['old'],transmitter:['c'],geometry:['x'],material:['x','c']})){
        const state={...a};
        for(const key of fields)state[key]=b[key];
        arms[name]=build(state);
      }
    }
  }
}
console.log(JSON.stringify({attempts,trials,pulses,requests:rows.map(r=>r.request)}));
