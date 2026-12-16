"use strict";
const {shape:s,results}=window.TUNING;
const $=q=>document.querySelector(q), canvas=$("canvas"), c=canvas.getContext("2d"), P=Pyro.kit(c);
let phase=0, last=0, playing=true, points=[], field, locus, rate, patch;
const dot=(a,b)=>a.reduce((z,x,i)=>z+x*b[i],0);
function solve(f,hz){
  const u=s.speed.map((_,j)=>s.cells.reduce((a,k,i)=>a+f[i]*s.v[3*i][j],0));
  const omega=2*Math.PI*hz;
  const response=[s.speed,s.speed.map(()=>-omega)].map(terms=>{
    const modal=terms.map((v,i)=>u[i]*v/(s.speed[i]**2+omega**2));
    return s.v.map(row=>dot(row,modal));
  });
  return {response,z:response.map(v=>dot(f,s.cells.map((_,i)=>v[3*i])))};
}
function tune(f){
  patch=f;
  locus=s.freq.map(h=>solve(f,h));
  const k=+$("#drive").value;
  rate=s.freq[k]; field=locus[k];
  $("#hz").textContent=rate.toFixed(2)+" Hz";
  const [x,y]=field.z;
  $("#reading").textContent="Gain "+Math.hypot(x,y).toFixed(4)+"   ·   Phase "+(Math.atan2(y,x)*180/Math.PI).toFixed(1)+"°   ·   16 moving points and 32 anchors";
}
tune(s.force);
if(locus.some((p,i)=>p.z.some((v,j)=>Math.abs(v-s.check[i][j])>1e-10)))throw Error("Python response mismatch");
$("#drive").oninput=()=>tune(patch);
$("#reset").onclick=()=>tune(s.force);
$("#pause").onclick=e=>{playing=!playing;e.target.textContent=playing?"Pause":"Resume";};
canvas.onclick=e=>{
  const b=canvas.getBoundingClientRect(),x=(e.clientX-b.left)*820/b.width,y=(e.clientY-b.top)*580/b.height;
  const d=s.cells.map(k=>Math.hypot(points[k][0]-x,points[k][1]-y));
  const near=d.indexOf(Math.min(...d));
  if(d[near]<45)tune(s.cells.map((_,i)=>+(i===near)));
};
function paint(now){
  if(playing)phase+=Math.min(.06,(now-last)/1000)*Math.min(1,rate)*2*Math.PI;
  last=now;P.ground(820,580,29);
  const [re,im]=field.response;
  const u=re.map((x,i)=>x*Math.cos(phase)-im[i]*Math.sin(phase));
  points=s.xyz.map(([x,y,z],i)=>{
    const j=3*s.cells.indexOf(i);
    if(j>=0){x+=u[j]*2;y+=u[j+1]*2;z+=u[j+2]*2;}
    return [410+232*(z-1.5)+75*x,178+154*y+60*x];
  });
  for(const [i,j] of s.bonds)P.thread(points[i],points[j],{a:.32,w:.75});
  points.forEach(([x,y],i)=>{
    const k=s.cells.indexOf(i);
    if(k<0)P.knot(x,y,3);
    else {P.ball(x,y,7+7*patch[k]);P.knot(x,y,2+4*patch[k]);}
  });
  const a=points[s.cells[patch.indexOf(Math.max(...patch))]];
  P.arrow(a[0],a[1],a[0]+70*Math.cos(phase),a[1]+56*Math.cos(phase));
  const xy=([x,y])=>[68+x*1180,393-y*1180];
  P.seg(68,393,480,393);P.seg(68,393,68,554);
  P.line(locus.map(o=>xy(o.z)),{w:2});P.ball(...xy(field.z),8);
  c.fillStyle=Pyro.ink(.95); c.font="italic 21px Georgia";
  c.fillText("Real →",395,380);c.fillText("− i",24,541);
  c.fillText("Force",540,410);c.fillText("Response",540,488);
  for(let m=0;m<2;m++){
    const lag=m?Math.atan2(field.z[1],field.z[0]):0;
    P.line(Array.from({length:101},(_,i)=>[540+i*2.35,446+m*78-23*Math.cos(phase-i*.1+lag)]),{w:2});
  }
  requestAnimationFrame(paint);
}
requestAnimationFrame(paint);
for(const [k,name] of Object.entries({full:"All cells",control:"Fading links",partial:"Rest only",elastic:"Elastic only",port:"Output arrow"})){
  const tr=$("tbody").insertRow();tr.insertCell().textContent=name;
  for(let i=0;i<3;i++)tr.insertCell().textContent=(results.reduce((a,r)=>a+r[k][i],0)*100/results.length).toFixed(1)+"%";
}
