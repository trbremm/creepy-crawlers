// Yang fork of Aster. Keep the parent source and its signed checkpoints intact.
// Both faces occupy the same bond. One load translates it, their difference
// bends it. Only the original living field can turn this strain into an action.
import {develop as cloud} from './hypercloud.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const vector=n=>Array(n).fill(0);
const valid=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

export function develop(board,saved,organ){
  const g=board.aster, unit=board.body.drive, xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,len])=>[0,1].map(i=>(xyz[b][i]-xyz[a][i])/len));
  const n=axes.length, size=(1+2*g.order)*(g.pace?.bands??1);
  const {aster,...base}=saved??{};
  let core=cloud(board,saved?base:undefined), time=base.time??null;
  const s=saved?structuredClone(aster):{
    even:axes.map(()=>vector(size)),odd:axes.map(()=>vector(size)),
    fast:vector(n),slow:vector(n),last:null,writes:0
  };
  if(!s||![s.even,s.odd].every(w=>w?.length===n&&w.every(v=>valid(v,size)))||
     !valid(s.fast,n)||!valid(s.slow,n)||!(s.last===null||valid(s.last,2))||
     !Number.isSafeInteger(s.writes)||s.writes<0)throw Error('invalid Aster memory');
  if(time===null){s.last=null;s.fast.fill(0);}
  return {
    save:()=>({...core.save(),aster:structuredClone(s)}),
    sense(sample,cut={}){
      const dt=time===null ? .1 : sample.t-time;
      if(!(dt>0&&dt<=.4))throw Error('Aster clock');
      time=sample.t;
      const p=sample.ports??{}, roll=p.applied_roll;
      let error=null, baseline=null, pressure=0, separation=0;
      const connected=valid(roll,2)&&valid(p.velocity,2)&&!cut.disconnected&&
        !['velocity','applied_roll'].includes(cut.sensor);
      const {gains,...modulation}=organ?.read(cut)??{};
      if(connected&&s.last&&!cut.memory){
        const prior=s.last, speed=Math.hypot(...roll);
        // Relative harmonics use only previous sensation and delivered action.
        const theta=Math.atan2(roll[1],roll[0])-Math.atan2(prior[1],prior[0]);
        const key=[1];
        for(let k=1;k<=g.order;k++)key.push(Math.cos(k*theta),Math.sin(k*theta));
        // Yang spreads each direction across overlapping log-speed bands.
        // Only the previous sensation can address this forecast.
        if(g.pace){
          const pace=cut.pace?0:Math.log2(1+Math.hypot(...prior)/unit);
          const angular=key.splice(0);
          for(let j=0;j<g.pace.bands;j++){
            const weight=Math.exp(-.5*((Math.min(g.pace.bands-1,pace)-j)/g.pace.width)**2);
            key.push(...angular.map(v=>v*weight));
          }
        }
        const baseRate=g.rate/dot(key,key), lag=Math.exp(-dt/g.tau);
        const initial=prior.map((v,i)=>lag*v+(1-lag)*roll[i]);
        const state=core.save();
        error=baseline=0;
        axes.forEach((axis,i)=>{
          const [bendGain,writeGain,readGain]=gains?.[i]??[1,1,1];
          const rate=baseRate*writeGain;
          const expected=dot(axis,initial)/unit;
          const even=dot(s.even[i],key), odd=dot(s.odd[i],key);
          const recalled=even+g.normals[1]*odd;
          const prediction=expected+(cut.forecast?0:readGain*recalled);
          const felt=dot(axis,p.velocity)/unit;
          const innovation=felt-prediction;
          error+=innovation**2;
          baseline+=(felt-expected)**2;
          separation+=Math.abs(2*odd);
          if(!cut.freeze){
            // Store predicted and experienced residuals with opposite normals.
            const a=prediction-expected,b=felt-expected;
            const shift=(a+b)/2-even;
            const bend=(g.normals[0]*a+g.normals[1]*b)/2-odd;
            for(let j=0;j<size;j++){
              s.even[i][j]+=rate*key[j]*shift;
              if(!cut.flat)s.odd[i][j]+=rate*key[j]*bend;
            }
            const request=dot(axis,roll)/unit;
            const load=speed>0?Math.tanh(request-felt-innovation):
              g.pace ? -g.pace.sensory_load*Math.tanh(innovation) : 0;
            s.fast[i]+=-Math.expm1(-dt/g.fast)*(load-s.fast[i]);
            s.slow[i]+=-Math.expm1(-dt/g.slow)*(s.fast[i]-s.slow[i]);
          }
          // Reorient with the seam. No endpoint, turn angle or world coordinate.
          const elastic=s.fast[i]+(cut.short?0:s.slow[i]);
          const strain=cut.silent?0:g.compliance*(-Math.expm1(-dt/board.body.recovery))*elastic*bendGain;
          state.bend[i]-=state.seams.sign[i]*strain;
          pressure+=Math.abs(strain);
        });
        organ?.settle(s.fast,state.familiar,dt,cut);
        if(!cut.freeze)s.writes++;
        if(pressure)core=cloud(board,state);
        error/=n;baseline/=n;
      }
      s.last=connected?p.velocity.slice():null;
      const result=core.sense(sample,cut);
      return {...result,aster:{error,baseline,pressure,separation,writes:s.writes,...modulation}};
    }
  };
}
