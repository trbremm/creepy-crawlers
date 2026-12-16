import {readFileSync} from 'node:fs';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create,integrator} from '../volumes/inertial_lobes.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const {board,mode,seed,ticks,noise}=JSON.parse(readFileSync(0,'utf8'));
function run(ports,n,unusedSigma=.001){
  const parameters={width:.30,height:.18,velocityNoise:noise*unusedSigma,accelerationNoise:noise*.01};
  const world=createTwin({parameters,start:[.15,.09],seed});
  let h=create(board,ports), other;
  const rows=[];
  for(let t=0;t<n;t++){
    const {acceleration}=world.observe();
    if(t===Math.floor(n/2)){
      other=h;
      h=create(board,ports,JSON.parse(JSON.stringify(h.save())));
    }
    const result=h.step(acceleration);
    if(other){
      assert.deepEqual(result,other.step(acceleration));
      if(t===Math.floor(n/2)+11){assert.deepEqual(h.save(),other.save());other=null;}
    }
    const {estimate,ends,intent:[x,y]}=result;
    const requested=Math.hypot(x,y);
    if(!Number.isFinite(requested))throw Error('bad intent');
    const allowed=Math.min(.65,requested);
    const truth=world.snapshot().robot.velocity;
    const after=world.interval({speed:allowed,heading:Math.atan2(y,x)},{},4);
    rows.push([...after.position,...estimate,...acceleration,...ends[0],...(ends[1]??[0,0]),
      x,y,allowed,after.command.speed,after.command.heading,world.contactCount('wall'),...truth]);
  }
  return rows;
}
if(mode==='check'){
  const f=integrator(board);
  let v=f.step([.5,-1]);
  for(let i=0;i<100;i++)v=f.step([0,0]);
  assert.ok(Math.hypot(v[0]-.01,v[1]+.02)<1e-12);
  assert.deepEqual(integrator(board).step([0,0]),[0,0]);
  assert.ok(Math.hypot(...f.step([-.5,1]))<1e-12);
  const trial=(ports,sigma)=>run(ports,100,sigma).map(row=>row.slice(0,6).concat(row.slice(10)));
  assert.deepEqual(trial(['estimate','estimate']),trial(['estimate','double'],10));
  assert.deepEqual(trial(['estimate','mirror']),trial(['mirror','estimate']));
  assert.deepEqual(trial(['x','y']),trial(['y','x']));
  console.log(JSON.stringify({coast:v,attempts}));
}else console.log(JSON.stringify({rows:run(board.routes[mode],ticks),attempts}));
