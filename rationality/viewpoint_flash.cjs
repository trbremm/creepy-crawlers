'use strict';
// node rationality/viewpoint_flash.cjs 65 0.18
const {flight,read,rad,wrap}=require('./viewpoint.cjs');
const {quantized}=require('./viewpoint_reader.cjs');

function summary(poses,origin,near,offset=0){
  let pass=0, worst=Infinity;
  for(let k=-6;k<6;k++){
    const [a,b]=[near,.22].map(d=>{
      const rows=poses.map(f=>read(f,(k*2.5+offset)*rad,d,null,quantized,origin));
      const mean=name=>Math.atan2(rows.reduce((s,r)=>s+Math.sin(r[name]),0),
                                rows.reduce((s,r)=>s+Math.cos(r[name]),0));
      const truth=mean('truth'), value=mean('value');
      return {truth,value,error:Math.abs(wrap(truth-value))};
    });
    const delta=wrap(b.truth-a.truth);
    const margin=Math.min(Math.abs(delta),Math.sign(delta)*wrap(b.value-a.value))-a.error-b.error;
    if(margin>1e-10) pass++;
    worst=Math.min(worst,margin/rad);
  }
  return {pass,worst};
}

function compare(side,gap,near){
  const flightPath=flight(side,25,gap+13);
  const frames=flightPath.slice(25+gap);
  const score=(poses,offset=0)=>summary(poses,flightPath[25].p,near,offset);
  const mid=frames[6];
  const shifted=poses=>score(poses,1.25).pass;
  const transfer={
    first:shifted([frames[0]]), last:shifted([frames[13]]),
    repeat:shifted(frames.map(()=>mid)), rotate:shifted(frames.map(f=>({...f,p:mid.p}))),
    translate:shifted(frames.map(f=>({...f,R:mid.R}))), all:shifted(frames)
  };
  return {side,gap,near,counts:frames.map(f=>score([f]).pass),average:score(frames),transfer};
}

const rows=[];
for(const side of [-1,1]) for(const gap of process.argv[2]?[Number(process.argv[2])]:[48,65,135])
  for(const near of process.argv[3]?[Number(process.argv[3])]:[.10,.18]){
    if(!(Number.isInteger(gap)&&gap>=14&&gap<=158&&near>=.05&&near<=.22))
      throw Error('Try a gap of 14 to 158 ms and a near distance of .05 to .22 m');
    rows.push(compare(side,gap,near));
  }
console.log(JSON.stringify(rows,null,2));
