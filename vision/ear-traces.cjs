const {wave} = require('../docs/bolt/thumper.js');
const {steering} = require('../docs/bolt/helix.js');

const rows=[];
for(const surface of ['flat','smooth','uneven'])for(const noise of [0,.04])
for(let j=0;j<12;j++)for(const direction of [1,-1]){
  const source=[1.6,.76];
  const signal=wave(source,surface,{phase:j*2*Math.PI/12});
  let seed=105+j;
  const uniform=()=>((seed=(1664525*seed+1013904223)>>>0)+.5)/2**32;
  const ears=['wound','mirror','twice'].map(steering);
  const x=[],range=[];
  for(let k=0;k<600;k++){
    const t=k/50,r=.65+direction*.22*Math.sin(2*Math.PI*t/4);
    const value=signal([source[0]-r,source[1]],t)+noise*Math.sqrt(-2*Math.log(uniform()))*Math.cos(2*Math.PI*uniform());
    for(const ear of ears)ear.delay.tick(value);
    if(k%5===4){
      const pressures=ears.map(({delay,pickup})=>{pickup.read(delay);return Array.from(pickup.pressure);});
      const [a,b,c]=pressures;
      if(a.some((v,i)=>v!==b[(5-i)%5]||v!==c[i]))throw Error('ear seam');
      x.push(a);
      range.push(r);
    }
  }
  rows.push({surface,noise,direction,x,range});
}
console.log(JSON.stringify(rows));
