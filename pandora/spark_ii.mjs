import {createTwin} from '../docs/sphero/twin.mjs';
import {field} from '../volumes/spark_ii.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const cuts={spark:{bypass:true},sparkII:{},noCuriosity:{noCuriosity:true},
            noError:{noError:true},noResistance:{noResistance:true},flatGain:{flatGain:true}};
const norm=v=>Math.hypot(...v);
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
function texture([x,y],seed){
  const u=(seed%13)*.14;
  return [26+5*Math.sin(75*x+u)*Math.cos(60*y-u),1+.16*Math.sin(95*y+u)*Math.sin(50*x)];
}
function sample(t,position,v,roll,seed){
  const [light,z]=texture(position,seed);
  return {t,light,velocity:v,ports:{velocity:v,applied_roll:roll,speed:[norm(v)],
    accelerometer:[0,0,z+.003*Math.cos(19*t+seed)]}};
}
function command(o){
  return [Math.min(255,Math.round(936*o.speed)),Math.round(o.heading*180/Math.PI)];
}
export function check(grow,board,state){
  const brain=grow(board,structuredClone(state)),ids=brain.dream('lifetime');
  const rows=[];
  for(let i=1;i<=8;i++){
    const p=sample((state.time??0)+i*.1,[.1,.1],[0,0],[0,0],123);
    const o=brain.sense(p);
    rows.push([command(o),o.inquiry,o.forecast]);
  }
  return {ids,hash:hash(rows),checkpoint:hash(brain.save())};
}
export function trial(grow,board,seed,mode,steps,arena="lower"){
  const cut=cuts[mode],open=arena==='open';
  const start={lower:[.037,.037],upper:[.158,.158],side:[.158,.037],open:[.65,.65]}[arena];
  const size=open?1.3:.195;
  assert(cut);
  const twin=createTwin({parameters:{width:size,height:size,motorTau:.17+.025*(seed%4),
    velocityNoise:.0003},start,seed});
  let b=grow(board),roll=[0,0],obs=twin.observe(),streak=0,longest=0;
  const rows=[],places=new Set();
  let state,probe;
  for(let i=0;i<steps;i++){
    const xy=twin.snapshot().robot.position;
    const p=sample(i/10,xy,obs.velocity,roll,seed);

    const o=b.sense(p,cut),[motor,angle]=command(o);
    assert.deepEqual(o.actions.roll,[o.speed,o.heading]);
    if(o.actions.brake[0])assert.equal(motor,0);
    const heading=angle*Math.PI/180,speed=motor/936;
    const drag=i>=64+seed%9&&i<118+seed%9;
    obs=twin.interval({speed,heading},{surfaceDrag:drag?7:0},20);
    const d=norm(sub(twin.snapshot().robot.position,xy));
    const stuck=motor>0&&d<.0004;
    streak=stuck?streak+1:0;longest=Math.max(longest,streak);
    places.add(xy.map(v=>Math.floor(v/.016)).join(','));
    rows.push({motor,angle,d,stuck,drag,away:norm(sub(xy,start))>.045,error:Math.abs(d*10-board.body.drive),
      drift:norm(sub(sub(xy,start),o.inquiry.xy)),interest:o.inquiry.interest});
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    if(i===127&&mode==='sparkII'){
      state=b.save();probe=check(grow,board,state);
      b=grow(board,JSON.parse(JSON.stringify(state)));
    }
  }
  // Common probe positions are read by the evaluator only. No steering input.
  const final=b.save(),reader=field(board.inquiry,final.inquiry),loss=[],blank=[];
  for(let x=0;x<8;x++)for(let y=0;y<8;y++){
    const xy=[(start[0]===.158?-1:1)*x*.016,(start[1]===.158?-1:1)*y*.016],prediction=reader.predict(xy);
    const truth=texture(xy.map((v,i)=>v+start[i]),seed);
    truth.forEach((v,i)=>{
      const target=Math.tanh((v-final.inquiry.base[i])/board.inquiry.units[i]);
      loss.push((target-prediction[i])**2);blank.push(target**2);
    });
  }
  const moving=rows.filter(r=>r.drag);
  return {seed,mode,arena,places:places.size,stalls:rows.filter(r=>r.stuck).length,longest,
    travel:rows.reduce((s,r)=>s+r.d,0),dragError:mean(moving.map(r=>r.error)),
    motor:mean(rows.map(r=>r.motor)),drift:mean(rows.map(r=>r.drift)),
    probeError:mean(loss),blank:mean(blank),trace:hash(rows),state,probe,
    escaped:rows.some(r=>r.away)};
}
