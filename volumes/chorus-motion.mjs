import {returns} from './cord-return.mjs';
import {settle,remember,blank,apertures} from './cord-priority.mjs';
import {step as pressure} from '../kraken/pressure_only.mjs';
import {upward,route} from '../docs/bolt/recall/curved.js';
import tree from '../sphero/terrain-router.mjs';
import {tissue} from './voice.mjs';

// Each axis has its own pair of opposed Chorus fields. Only the frozen
// anatomy and learned now/delay contacts are shared between the six ears.
export function motion(g,leaf,saved,cut={}){
  const n=g.inp.length,zero=()=>Array(n).fill(0);
  const field=tissue({...leaf,ports:[]});
  const sites=g.motor.sites.map(i=>leaf.inputs[i]),out=sites.map(i=>i+g.motor.offset);
  const vector=!!g.motor.seed;
  // Matched delay-line comparison only. The live reader has no sample tape.
  const tape=cut.tape?Array.from({length:6},()=>Array(g.delay).fill(0)):null;
  const s=saved?structuredClone(saved):{
    clouds:Array.from({length:12},zero),integral:Array(6).fill(0),slow:Array(6).fill(0),
    pending:null,heading:0,...(vector?{phase:g.motor.seed.slice()}:{}),
    cells:Array.from({length:16},()=>({last:null,change:0,visits:0,
      conductance:sites.map(()=>vector?0:1)}))
  };
  const transfer=g.returns&&returns(g.returns,saved?.transfer);
  const plastic=g.night?.priority;
  if(plastic&&!saved)for(const c of s.cells)c.credit=blank();
  if(g.night){
    if(!saved)s.pressure=g.night.sites.map(()=>0);
    if(s.pressure?.length!==g.night.sites.length||!s.pressure.every(Number.isFinite))
      throw Error('Invalid night pressure');
  }
  if((vector&&(s.phase?.length!==2||!s.phase.every(Number.isFinite)))||
    s.clouds.length!==12||s.clouds.some(x=>x.length!==n||!x.every(Number.isFinite))||
    s.integral.length!==6||!s.integral.every(Number.isFinite)||s.cells.length!==16||
    s.slow?.length!==6||!s.slow.every(Number.isFinite)||
    s.cells.some(c=>c.conductance.length!==sites.length||
      !c.conductance.every(x=>Number.isFinite(x)&&x>=0&&x<=1)))
    throw Error('Invalid Chorus motion checkpoint');
  function advance(x,u){
    const y=zero();
    for(let i=0;i<n;i++){
      const row=g.idx[i],w=g.w[i];
      let z=0;
      for(let j=0;j<row.length;j++)z+=w[j]*x[row[j]];
      y[i]=Math.tanh(1.5*z+g.bias[i]+.6*u*g.inp[i]);
    }
    return y;
  }
  function listen(k,u){
    const pos=s.clouds[2*k]=advance(s.clouds[2*k],u);
    const neg=s.clouds[2*k+1]=advance(s.clouds[2*k+1],-u);
    let now=0,past=0;
    for(let i=0;i<n;i++){
      const d=(pos[i]-neg[i])*.5;
      now+=g.ports[i][0]*d;past+=g.ports[i][1]*d;
    }
    return [now,past];
  }
  function step(sample,dt,gap,query=true){
    if(transfer&&s.pending){
      const q=s.pending;
      q.effort+=dt*sample.command.speed/1.275;
      q.reach=Math.max(q.reach,Math.hypot(...sample.position.map((x,k)=>x-q.position[k])));
    }
    const a=sample.accelerometer,r=sample.attitude,w=sample.gyroscope;
    const valid=dt>0&&dt<=gap;
    const accel=[a?.x,a?.y,a?.z,r?.pitch,r?.roll].every(Number.isFinite);
    const gyro=[w?.x,w?.y,w?.z].every(Number.isFinite);
    const p=accel?r.pitch*Math.PI/180:0,b=accel?r.roll*Math.PI/180:0;
    // Remove the static gravity estimate in sensor coordinates.
    const gravity=[Math.sin(b)*Math.cos(p),-Math.sin(p),Math.cos(b)*Math.cos(p)];
    const past=[],now=[];
    for(let k=0;k<6;k++){
      const i=k%3,axis='xyz'[i];
      if(!valid||!(k<3?accel:gyro)){
        if(tape)tape[k].fill(0);
        s.clouds[2*k]=zero();s.clouds[2*k+1]=zero();
        s.slow[k]=s.integral[k]=now[k]=past[k]=0;
        continue;
      }
      const raw=k<3?a[axis]-gravity[i]:w[axis];
      const u=(k<3?cut.accel:cut.gyro)?0:raw/g.scales[k];
      const bounded=Math.max(-1,Math.min(1,u));
      [now[k],past[k]]=cut.direct||tape?[bounded,0]:listen(k,bounded);
      if(tape){past[k]=tape[k].shift();tape[k].push(bounded);}
      if(cut.noLag)past[k]=0;
      s.integral[k]=(cut.noHistory?0:Math.exp(-dt/g.tau)*s.integral[k])+now[k]*dt;
      // The slower contact integrates the first one's previous activity.
      // It can remain displaced even when an opposing pulse cancels area.
      s.slow[k]+=(1-Math.exp(-dt/g.slow))*(s.integral[k]-s.slow[k]);
    }
    // Four groups, each with three axis contacts and a delayed axial
    // contact. Preserve polarity until AFTER the upward tree has read it.
    const bits=[];
    for(const offset of [0,3])for(const sign of [1,-1]){
      for(let k=offset;k<offset+3;k++){
        const area=s.integral[k]+(cut.single?0:s.slow[k]);
        bits.push(+(sign*area>.1*g.floor));
      }
      bits.push(+(sign*past[offset===0?0:5]>g.floor));
    }
    const complete=valid&&accel&&gyro;
    let leaf;
    if(complete&&query){
      const regions=cut.flat?[0,4,8,12].map(i=>+bits.slice(i,i+4).some(Boolean)):
        upward(bits).slice(1).map(x=>+(x>0));
      const key=regions.reduce((v,bit,i)=>v+(bit<<i),0);
      [leaf]=cut.flat?[key]:route(tree,[key],cut.mute);
    }
    const cell=s.cells[leaf];
    const delta=now.map((u,k)=>u*g.scales[k]*dt*(k<3?9.80665:1));
    return {
      input:{...sample,accelerometer:accel?Object.fromEntries(
        gravity.map((v,i)=>['xyz'[i],v+now[i]*g.scales[i]])):null},
      turn:cut.transport?0:delta[5]*Math.PI/180,
      trace:{leaf:leaf??null,complete,delta,integral:s.integral.map((v,i)=>
        v*g.scales[i]*(i<3?9.80665:1)),visits:cell?.visits??0,
        doubt:cut.read?0:(cell?.change??0)*g.coupling}
    };
  }
  // The chosen contact retains its address until feedback, even if the
  // body rotates into another sensory region while the roll is in flight.
  function ask(leaf,position){
    const address=cut.swap&&leaf!==null?leaf^12:leaf;
    const weights=cut.read?null:s.cells[address]?.conductance;
    if(vector){
      // Opposed x and y impulses. No angular bins or winning contact.
      const [x,y]=s.phase;
      const inputs=[x,-x,y,-y].map((v,i)=>v+g.motor.recall*(weights?.[i]??0));
      field.pulse(sites,inputs,out);
      field.step({});
      const [a,b,c,d]=field.displacement(out);
      if(Math.hypot(a-b,c-d)>1e-12)s.heading=Math.atan2(c-d,a-b);
      s.pending={leaf,position:position?.slice()??null,...(transfer?{reach:0,effort:0}:{})};
      return;
    }
    field.pulse(sites,weights??sites.map(()=>1),out);
    field.step({});
    const drive=field.displacement(out);
    const i=drive.indexOf(Math.max(...drive));
    s.heading=g.motor.angles[i];
    s.pending={leaf,i,position:position?.slice()??null};
  }
  function hear(answer,position,writeGain=1){
    const pending=s.pending;
    s.pending=null;
    if(!pending)return;
    const cell=s.cells[pending.leaf];
    let evidence;
    if(vector){
      const [x,y]=[Math.cos(s.heading),Math.sin(s.heading)];
      const [dx,dy]=position&&pending.position?
        position.map((v,j)=>v-pending.position[j]):[0,0];
      const gain=Math.min(1,Math.max(0,(dx*x+dy*y)/g.motor.travel));
      // Less progress leaves more rotation in the next motor impulse.
      const turn=g.motor.spin*(1-.86*gain);
      s.phase=[x*Math.cos(turn)-y*Math.sin(turn),x*Math.sin(turn)+y*Math.cos(turn)];
      if(!cell||cut.write||!position||!pending.position)return;
      const length=Math.max(g.motor.travel,Math.hypot(dx,dy));
      const achieved=[dx,-dx,dy,-dy].map(v=>gain*Math.max(0,v)/length);
      if(g.night){
        // Commit only after hear returns to the pending address. The
        // four terminals retain an exponentially weighted local trace.
        const first=5*pending.leaf;
        const ports=[...achieved,1].map((v,i)=>[first+i,
          .5*(v-g.night.retention*s.pressure[first+i])]);
        s.pressure=pressure(g.night,s.pressure,ports);
      }
      let rate=g.motor.rate;
      if(plastic){
        // Compare both earlier forecasts before using this outcome to write.
        evidence={address:pending.leaf,achieved,prior:cell.conductance.slice()};
        settle(plastic,cell.credit,achieved);
        remember(cell.credit.wake,cell.conductance,
          achieved.map((v,k)=>cell.conductance[k]+rate*(v-cell.conductance[k])));
        rate*=apertures(g.night,s.cells,'wake')[pending.leaf];
      }
      if(transfer&&pending.effort>0){
        const measured=pending.reach/pending.effort;
        const {forecast,credit}=transfer.observe(measured);
        const base=rate;
        rate=Math.min(1,rate*(1+g.returns.depth*credit));
        evidence.context={measured,forecast,credit,base,rate};
      }
      if(writeGain!==1)rate=Math.min(1,rate*writeGain);
      if(evidence&&writeGain!==1)evidence.effectiveRate=rate;
      achieved.forEach((value,i)=>{
        cell.conductance[i]+=rate*(value-cell.conductance[i]);
      });
    }else if(!cell||cut.write)return;
    else if(position&&pending.position){
      const i=pending.i;
      const [dx,dy]=position.map((x,j)=>x-pending.position[j]);
      const progress=Math.hypot(dx,dy);
      if(Number.isFinite(progress)){
        const target=Math.min(1,progress/g.motor.travel);
        cell.conductance[i]+=g.motor.rate*(target-cell.conductance[i]);
      }
    }
    if(cell.last!==null)
      cell.change+=g.plasticity*(Number(cell.last!==answer)-cell.change);
    cell.last=answer;
    cell.visits++;
    if(evidence)return {...evidence,written:cell.conductance.slice()};
  }
  function taps(ids){
    return ids.map((site,i)=>{
      const k=2*(i%6);
      return s.clouds[k][site]-s.clouds[k+1][site];
    });
  }
  function save(){
    const state=structuredClone(s);
    if(transfer)state.transfer=transfer.save();
    return state;
  }
  return {step,hear,ask,taps,discard:()=>{s.pending=null;transfer?.gap();},heading:()=>s.heading,save};
}
