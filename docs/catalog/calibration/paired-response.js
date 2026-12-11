// Each pair names the source rail heard at the receiver's two terminals.
// Interchanging the endpoints reverses a differential port.
export const straight = Object.freeze([0,1]);
export const crossed = Object.freeze([1,0]);
// Compose joins by following each receiver terminal back to its source.
export function joinSockets(first,second) {
  return first[second[0]]===0 ? straight : crossed;
}
function readSocket(value, endpoints) {
  const rails=[value,0];
  return rails[endpoints[0]]-rails[endpoints[1]];
}

// Scalar reference for two local links contributing to one measured response.
// Inputs share units: each trace is the signed response expected at unit gain.
export class PairedResponseCalibration {
  constructor(response=[1,1], wiring=[straight,straight]) {
    if(!Array.isArray(response)||response.length!==2||
       !response.every(v=>Number.isFinite(v)&&v>=0.45&&v<=1.3)){
      throw new RangeError('Expected two response coefficients in [0.45, 1.3].');
    }
    this.response=response.slice();
    if(wiring.length!==2 || !wiring.every(pair=>pair===straight || pair===crossed))
      throw new RangeError('Choose straight or crossed terminals for each socket.');
    this.wiring=wiring.slice();
    this.clearTransient();
  }
  clearTransient() {
    this.samples=[[0,0]];
    this.newest=0;
    this.bias=0;
  }
  advance(left,right) {
    if(!Number.isFinite(left)||!Number.isFinite(right))throw new RangeError('Expected finite traces.');
    this.newest++;
    this.samples.unshift([readSocket(left,this.wiring[0]),readSocket(right,this.wiring[1])]);
    if(this.samples.length>8)this.samples.pop();
  }
  observe(tick,measured) {
    const age=this.newest-tick;
    if(!Number.isInteger(tick)||age<0||age>=this.samples.length||!Number.isFinite(measured))return;
    const [left,right]=this.samples[age];
    const energy=left*left+right*right;
    const error=measured-this.bias-left*this.response[0]-right*this.response[1];
    if(energy<0.0001)this.bias+=0.08*error;
    if(energy<0.003)return;
    const step=0.035*error/(0.08+energy);
    this.response=[left,right].map((local,i)=>Math.max(0.45,Math.min(1.3,this.response[i]+step*local)));
  }
}
