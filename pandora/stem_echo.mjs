import {createInterface} from 'node:readline';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create} from '../volumes/fractal.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const lines=createInterface({input:process.stdin})[Symbol.asyncIterator]();
async function receive(){return JSON.parse((await lines.next()).value);}
const send=x=>console.log(JSON.stringify(x));
const {board,seed,ticks}=await receive();
const world=createTwin({parameters:{width:.30,height:.18,accelerationNoise:.01,velocityNoise:.001},
  seed,start:[.15,.09]});
let h=create(board),other=null,pulse=null,probe=null;
const rows=[],tests=[];
const tips=n=>n.children.length?n.children.flatMap(tips):n.acceleration;
for(let t=0;t<ticks;t++){
  const {acceleration}=world.observe();
  if(t===ticks/2){
    other=h;
    h=create(board,JSON.parse(JSON.stringify(h.save())));
  }
  const project=t>0&&t%board.tree.period===0;
  const before=project||pulse?h.save():null;
  const d=h.sense(acceleration,pulse?.full);
  if(other)assert.deepEqual(d,other.sense(acceleration,pulse?.full));
  if(pulse){
    const [a,b]=pulse.full.spectra;
    const zero=a.map(()=>[0,0]);
    for(const spectra of [[a,zero],[zero,b]]){
      const isolated=create(board,before).sense(acceleration,{spectra});
      assert.ok(isolated.faces.flat().every(v=>v===0));
    }
    const flipped=create(board,before).sense(acceleration,{spectra:[b,a]});
    assert.deepEqual(flipped.faces,[d.faces[1],d.faces[0]]);
    send({t,faces:d.faces});
  }
  const [x,y]=d.request;
  const allowed={speed:Math.min(.65,Math.hypot(x,y)),heading:Math.atan2(y,x)};
  const delivered=[Math.cos(allowed.heading)*allowed.speed,Math.sin(allowed.heading)*allowed.speed];
  let echo=null,cut;
  if(project){
    send({t,history:[acceleration,...rows.slice(1-board.seam.fingers).reverse().map(r=>r.acceleration)],action:delivered});
    echo=await receive();
    const fork=create(board,before);
    assert.deepEqual(fork.sense(acceleration,null),d);
    cut=fork.commit(delivered,true).roots;
  }
  const result=h.commit(delivered,project,echo);
  if(other){
    assert.deepEqual(result,other.commit(delivered,project,echo));
    if(t===ticks/2+26){assert.deepEqual(h.save(),other.save());other=null;}
  }
  if(pulse)probe={copy:create(board,before),peak:0,age:0};
  if(probe){
    const control=probe.copy.sense(acceleration,pulse?.cut);
    probe.copy.commit(delivered,false);
    probe.peak=Math.max(probe.peak,Math.hypot(...control.request.map((v,i)=>v-d.request[i])));
    if(++probe.age===4){tests.push(probe.peak);probe=null;}
  }
  pulse=null;
  if(project){
    const branches=result.roots.map((root,j)=>Math.hypot(...tips(root).map((v,i)=>v-tips(cut[j])[i])));
    send({t,roots:result.roots,cut,branches});
    pulse=await receive();
  }
  const after=world.interval(allowed,{},4);
  assert.deepEqual(after.command,allowed);
  rows.push({t,acceleration,...d,delivered,forecast:result.forecast,position:after.position});
}
send({attempts,rows,tests,state:h.save()});
