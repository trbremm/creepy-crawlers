// Hold each source shape fixed during one interrogation. Only local forces
// and the query cross the seam. Scoring happens outside the receiver.
(()=>{
const d=window.RECEIVER, h=d.head;
function run(shape,q,leak,limit,plastic,material=null){
  const u=Array(48).fill(0), rest=d.J.map(()=>0);
  let state=d.base.map(()=>0), maximum=0;
  const force=shape.flatMap((v,i)=>v.map((a,k)=>{
    const x=(1-leak)*a+leak*d.mix[i].reduce((z,w,j)=>z+w*shape[j][k],0);
    return 15*(limit?limit*Math.tanh(x/limit):x)+.035*q*d.query[i][k];
  }));
  for(let tick=0;tick<6;tick++){
    const strain=d.J.map((row,i)=>dot(row,u)-rest[i]);
    for(let i=0;i<48;i++){
      const pull=d.J.reduce((a,row,j)=>a+row[i]*strain[j],0);
      u[i]+=d.dt*(force[i]-3*u[i]-2*pull);
      maximum=Math.max(maximum,Math.abs(u[i]));
    }
    for(let i=0;i<rest.length;i++){
      const e=strain[i], cap=.06*d.length[i];
      rest[i]=Math.max(-cap,Math.min(cap,rest[i]+plastic*d.plastic*Math.sign(e)*Math.max(0,Math.abs(e)-.0002*d.length[i])));
    }
    const bend=material?.bank(u,state);
    state=state.map((a,i)=>a+d.alpha*(Math.tanh((bend?.[i]??0)+dot(u.slice(3*i,3*i+3),h.receptors[i])+dot(state,d.W[i])+d.base[i])-a));
  }
  return [dot(state,h.head)+h.bias,maximum];
}
function update(){
  const leak=+$("#leak").value/100, limit=+$("#limit").value, plastic=+$("#yield").value/100;
  const counts=[0,0,0,0];let peak=0;
  d.x.forEach((shape,i)=>{
    const [z,p]=run(shape,d.q[i],leak,limit,plastic,window.HyperBench);
    if(!leak&&!limit&&!plastic&&Math.abs(run(shape,d.q[i],0,0,0)[0]-d.check[i])>1e-8)throw Error("Receiver verification failed");
    counts[Math.floor(i/2)%4]+=+(z*d.y[i]>0);
    peak=Math.max(peak,p);
  });
  $("#bleed").textContent=100*leak+"%";
  $("#stored").textContent=Math.round(100*plastic)+"%";
  $("#correct").textContent=counts.reduce((a,b)=>a+b)+" / 32 correct";
  $("#details").textContent="Peak shift "+peak.toFixed(5)+" · Counts by delay "+counts.join(" / ");
}
for(const id of ["#leak","#limit","#yield"])$(id).oninput=update;
update();
})();
