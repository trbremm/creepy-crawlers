import {address,route,upward} from './curved.js';

// A second attribute of the arena's places. Presence means "heard here".
// It must never set a contact bit or suppress a startle.
export class SoundMap {
  constructor(terrain,Register) {
    this.terrain=terrain;
    this.Register=Register;
    this.clear();
  }
  clear(){
    this.banks=Array.from({length:6},()=>Array(128).fill(null));
    this.samples=0;
    this.reads=0;
    this.fields=['x','y','cycles','amplitude','low','tone','high'].map(()=>new this.Register());
  }
  write(pos,reading){
    const [leaf]=route(this.terrain.router,[address(pos)]);
    if(leaf===undefined)return;
    const bank=this.banks[Math.floor(pos[1]*4)];
    const cell=this.terrain.place(pos);
    if(!cell)return;
    bank[leaf]=cell;
    const values=[...pos,reading.cycles,reading.amplitude,...reading.spectrum.slice(9,12)];
    this.samples++;
    this.fields.forEach((field,i)=>field.write(cell,values[i],this.samples));
  }
  snapshot(cell){
    const [x,y,cycles,amplitude,low,tone,high]=this.fields.map(f=>f.read(cell).mean);
    return {pos:[x,y],center:cell.center,cycles,amplitude,bands:[low,tone,high]};
  }
  // Only for the display. The pilot has to request the addresses below.
  display(){
    return this.banks.flatMap(row=>row.filter(Boolean).map(c=>this.snapshot(c)));
  }
  recall(){
    const points=[];
    for(const row of this.banks){
      for(let base=0;base<128;base+=16){
        const mask=row.slice(base,base+16).map(cell=>Number(Boolean(cell)));
        if(!mask.includes(1))continue;
        const [root,...patches]=upward(mask);
        if(this.terrain.mode==='quiet-up'||root<=0)continue;
        const requests=[];
        for(let q=0;q<4;q++)if(patches[q]>0)
          for(let k=0;k<4;k++)requests.push(base+4*q+k);
        for(const leaf of route(this.terrain.router,requests,this.terrain.mode==='quiet-down')){
          if(row[leaf])points.push(this.snapshot(row[leaf]));
        }
      }
    }
    this.reads=points.length;
    return points;
  }
}

// The receiver sees only the scalar stream. The known wavelength converts
// accumulated phase to a change in distance from this trip's starting pose.
const range=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
export function infer(points,origin,wavelength){
  if(points.length<6||Math.max(...points.map(p=>Math.abs(p.cycles)))<.03)return null;
  // Reject a stationary or collinear survey and a flat, delay-free tone.
  let span=0;
  for(const a of points)for(const b of points)
    span=Math.max(span,Math.abs((a.pos[0]-origin[0])*(b.pos[1]-origin[1])-
      (a.pos[1]-origin[1])*(b.pos[0]-origin[0])));
  if(span<.035)return null;
  let best=null,loss=Infinity;
  for(let i=4;i<=124;i++)for(let j=4;j<=92;j++){
    const candidate=[i/64,j/64];
    const initial=range(candidate,origin);
    let error=0;
    for(const {pos,cycles} of points)
      error+=(initial-range(candidate,pos)-cycles*wavelength)**2;
    if(error<loss){loss=error;best=candidate;}
  }
  const rms=Math.sqrt(loss/points.length);
  return rms<.035 ? {goal:best,rms} : null;
}

export class ListeningTrip {
  constructor(map,ear,start){
    this.map=map;
    this.ear=ear;
    this.start=start.slice();
    this.mix=ear.receiver(true);
    this.tick=0;
    this.offset=0;
    this.fit=this.locate();
    this.recalled=Boolean(this.fit);
    this.course=this.fit?[this.fit.goal]:[[.86,1.18],[.86,.75]];
  }
  locate(){
    return infer(this.map.recall(),this.start,this.ear.speed/this.ear.carrier);
  }
  // Two seconds between first and last complete carrier frames at rest.
  // Negative times model a listening interval before the arena clock starts.
  tune(signal){
    const mix=this.ear.receiver();
    let frame;
    for(let k=0;k<105;k++)frame=mix(signal(this.start,(k-105)/50),k);
    this.offset=frame.cycles/2;
  }
  hear(value,pose){
    const reading=this.mix(value,this.tick++);
    if(!reading||reading.amplitude<.01)return;
    reading.cycles=(reading.cycles-this.offset*(this.tick-5)/50)*
      this.ear.carrier/(this.ear.carrier+this.offset);
    this.map.write(pose,reading);
    this.last=reading;
  }
  advance(index){
    if(index!==this.course.length||this.corrected)return;
    const next=this.locate();
    if(this.fit){
      this.corrected=true;
      if(!next||range(this.fit.goal,next.goal)<.09)return;
    }
    this.fit=next;
    if(this.fit)this.course.push(this.fit.goal);
  }
}
