"use strict";
const $=s=>document.querySelector(s), canvas=$("canvas"), c=canvas.getContext("2d");
const P=Pyro.kit(c),N=canvas.width, k=2*Math.PI/14, cos=Math.cos;
let x0=0,y0=0,mode=1,drag=false,scheduled=false;
P.ground(N,N,25);
const wood=c.getImageData(0,0,N,N);
// A coarse sheet per grating. Interpolate the displacement so the patch
// boundaries never become a third grating. Only gestures advance the sheets.
const side=13;
let sheets=[{},{}];
function deform(fn,key,ticks){
  const load=Array.from({length:side*side},(_,i)=>
    2*fn(N*(i%side/(side-1)-.5),N*(Math.floor(i/side)/(side-1)-.5))-1);
  let drive;
  for(let n=0;n<ticks;n++) drive=HyperBench.sites(key,load,()=>load.map((_,i)=>
    ({x:i%side*.28,y:Math.floor(i/side)*.28,z:0})));
  return (i,j)=>{
    const x=i*(side-1)/N,y=j*(side-1)/N,a=x|0,b=y|0,u=x-a,v=y-b,k=b*side+a;
    return (1-v)*((1-u)*drive[k]+u*drive[k+1])+v*((1-u)*drive[k+side]+u*drive[k+side+1]);
  };
}
let repaintField;
globalThis.addEventListener?.('davinci-redraw', () => repaintField?.());
function draw(ticks=1){
  scheduled=false;
  const a=+$("#a").value*Math.PI/180,b=+$("#b").value/100,d=+$("#d").value,f=+$("#f").value/100;
  const u=cos(a),v=Math.sin(a),image=c.createImageData(N,N);
  const ring=(x,y)=>.5+.5*cos(k*b*Math.sqrt((x-x0)**2+(y-y0)**2));
  const grid=(x,y)=>.5+.25*(cos(k*((u-1)*x-v*y))+cos(k*(v*x+(u-1)*y)));
  const dr=deform(ring,sheets[0],ticks),dg=deform(grid,sheets[1],ticks);
  let delta=0;
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){
    const x=i-N/2,y=j-N/2,r=ring(x,y),g=grid(x,y);
    const gx=x+80*d*(r-.5+dr(i,j)),rx=x+80*d*(g-.5+dg(i,j));
    const rg=r*grid(gx,y),gr=g*ring(rx,y);
    delta+=(rg-gr)**2;
    const value=mode===0?r*g:mode===1?rg:gr;
    const X=mode===1?gx:x, R=k*Math.sqrt(((mode===2?rx:x)-x0)**2+(y-y0)**2);
    const fine=.5+(cos(R)+cos((1+b)*R)+cos(k*X)+cos(k*y)+cos(k*(u*X-v*y))+cos(k*(v*X+u*y)))/12;
    const ink=Math.min(1,.94*value+f*(fine-.2));
    const p=4*(j*N+i);
    for(let n=0;n<3;n++)image.data[p+n]=wood.data[p+n]*(1-ink)+[57,26,10][n]*ink;
    image.data[p+3]=255;
  }
  repaintField = () => {
    c.putImageData(image,0,0);P.ball(x0+N/2,y0+N/2,6);P.knot(x0+N/2,y0+N/2,2);
  };
  repaintField();
  $("#meter").textContent="Difference between nesting orders · "+Math.sqrt(delta/(N*N)).toFixed(4)+" RMS";
  for(const [name,value] of Object.entries({angle:$("#a").value+"°",pitch:100*b,fine:100*f,bend:d}))
    $("#"+name).textContent=typeof value==="string"?value: name==="bend"?value.toFixed(2):+value.toFixed(1)+"%";
  document.querySelectorAll("[data-k]").forEach(el=>el.setAttribute("aria-pressed",+el.dataset.k===mode));
}
function redraw(){if(!scheduled){scheduled=true;requestAnimationFrame(()=>draw())}}
function move(e){
  if(!drag)return;
  const rect=canvas.getBoundingClientRect();
  x0=N*((e.clientX-rect.left)/rect.width-.5);y0=N*((e.clientY-rect.top)/rect.height-.5);redraw();
}
canvas.onpointerdown=e=>{drag=true;canvas.setPointerCapture(e.pointerId);move(e)};
canvas.onpointermove=move;
canvas.onpointerup=canvas.onpointercancel=()=>{drag=false};
document.querySelectorAll("[data-k]").forEach(el=>el.onclick=()=>{mode=+el.dataset.k;redraw()});
document.querySelectorAll("input").forEach(el=>el.oninput=redraw);
$("#hold").onclick=()=>draw(12);
$("#reset").onclick=()=>{sheets=[{},{}];x0=y0=0;mode=1;document.querySelectorAll("input").forEach(el=>el.value=el.defaultValue);redraw()};
draw();
