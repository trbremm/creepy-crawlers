// One motion question per bond. Reader competition is the existing Atlas rule.
import {bank, response, update} from './aster_atlas.mjs';
import {develop as voice} from './voice.mjs';
import {develop as spark} from './effort.mjs';
import {develop as yang} from './yang.mjs';

const project=([a,b],[x,y])=>a*x+b*y;
const finite=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
const clamp=x=>Math.max(-1,Math.min(1,x));

export function develop(board,saved){
  const {motionAtlas,...base}=saved??{};
  const parent=board.aster?yang:spark;
  const build=s=>voice(board,s,parent);
  let core=build(saved?base:undefined);
  const g=board.atlas, law=board.receptors, unit=board.body.drive;
  const maps=bank(g), xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>[0,1].map(j=>(xyz[b][j]-xyz[a][j])/l));
  const sites=motionAtlas?structuredClone(motionAtlas.sites):axes.map(()=>({
    pick:-1,old:{base:0,support:0},readers:maps.nodes.map(()=>({gain:0,w:[0,0,0,0]}))
  }));
  let last=base.time==null?null:motionAtlas?.last??null;
  if((last!==null&&!finite(last,2))||sites.length!==axes.length||sites.some(s=>
      !Number.isInteger(s.pick)||s.pick< -1||s.pick>=maps.nodes.length||
      !Number.isFinite(s.old.base)||!Number.isSafeInteger(s.old.support)||s.old.support<0||
      s.readers.length!==maps.nodes.length||s.readers.some(r=>!finite(r.w,4)||!Number.isFinite(r.gain))))
    throw Error('Invalid motion atlas');
  return {
    save:()=>({...core.save(),motionAtlas:structuredClone({last,sites})}),
    sense(sample,cut={}){
      const p=sample.ports,roll=p?.applied_roll,v=p?.velocity;
      const connected=finite(v,2)&&finite(roll,2)&&!cut.disconnected&&
        !['velocity','applied_roll'].includes(cut.sensor);
      const before=core.save();
      const intent=core.sense(sample,cut);
      let pressure=0,chosen=0,deep=0,error=null,mean=null;
      if(connected&&last){
        const next=core.save(), body=[...last,...roll].map(x=>x/unit);
        error=mean=0;
        axes.forEach((axis,i)=>{
          const s=sites[i],b=s.old;
          const prior=project(last,axis)/unit, drive=project(roll,axis)/unit;
          // Prior tissue and delivered roll only. Current velocity is the held-out outcome.
          const x=[...body,prior,drive,drive-prior,Math.hypot(...last)/unit,
            Math.tanh(before.bend[i]),before.familiar[i],before.seams.sign[i],
            Math.tanh(before.seams.load[i]),before.seams.resistance[i],
            before.aster?.fast[i]??0,before.aster?.slow[i]??0,Math.hypot(...roll)/unit];
          const scale=Math.hypot(1,...x);
          const f=maps.read(x.map(a=>a/scale));
          const signal=response(s,f,g);
          const predicted=clamp(b.base+signal);
          const y=Math.tanh(project(v,axis)/unit-drive);
          error+=(y-predicted)**2;
          mean+=(y-b.base)**2;
          if(s.pick>=0){
            chosen++;
            if(maps.nodes[s.pick].parent>=0)deep++;
          }
          const force=cut.muteChart?0:law.coupling*Math.tanh(signal);
          next.bend[i]-=next.seams.sign[i]*force;
          pressure+=Math.abs(force);
          if(!cut.freeze&&!cut.lock){
            update(s,f,y,board,maps.nodes,cut.rootsOnly);
            b.base+=law.baseline*(y-b.base);
            b.support++;
          }
        });
        if(pressure)core=build(next);
        error/=sites.length;mean/=sites.length;
      }
      last=connected?v.slice():null;
      return {...intent,atlas:{error,mean,pressure,chosen,deep}};
    }
  };
}
