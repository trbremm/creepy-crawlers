// Interleaved pressure sheets. A contact carries its own delayed wave.
// Its torsion transports the two quadratures and changes the receiving aperture.
import {step} from '../kraken/pressure_only.mjs';
import {sensors} from './embryogenesis.mjs';
import {cascade} from './pressure_cascade.mjs';

const limit=x=>Math.max(-1,Math.min(1,x));
const edge=(from,gain,gate=-1)=>({from,gain,gate,sensitivity:1});
const blank={leak:0,edges:[]};

export function embryo(g,saved,cut={}){
  const m=g.material,n=g.xyz.length,L=cut.single?1:m.clocks.length;
  const off=new Set(cut.remove),clocks=m.clocks;
  const s=structuredClone(saved??{t:0,ids:[],born:{},events:[],p:Array(n*L*3).fill(0),
    cells:Array(n*L).fill(null),bonds:[]});
  if(s.p.length!==3*n*L)throw Error('wrong stack depth');
  const live=new Set(s.ids),sheet={sites:Array(n*L*3).fill(blank)};
  const site=(i,k)=>i*L+k;
  function attach(a,b){
    s.bonds.push({a,b,x:0,y:0,rest:0,bend:0,credit:0,gain:.5});
  }
  function bud(i){
    s.born[i]=s.t;s.ids.push(i);live.add(i);
    for(let k=0;k<L;k++){
      const a=site(i,k),theta=g.angle[i]+k*g.angle[(i+1)%n];
      s.cells[a]={gain:1,omega:g.omega[i],error:0,load:0};
      s.p[3*a]=.18*Math.cos(theta);s.p[3*a+1]=.18*Math.sin(theta);
      if(k&&!cut.parallel){attach(a,a-1);attach(a-1,a);}
      for(const j of g.neighbors[i])if(live.has(j)){
        // Adjacent levels cross on selected spatial bonds. The reverse
        // contact has independent material and carries the opposite route.
        const shift=cut.parallel||cut.aligned||L===1?0:
          Math.floor(3*g.tie[(i+j)%n])-1;
        const b=site(j,(k+shift+L)%L);
        attach(a,b);attach(b,a);
      }
    }
  }
  if(!saved)[...g.ports,...g.founders].forEach(bud);
  function mount(i){
    if(off.has(i))return;
    for(let k=0;k<L;k++){
      const a=site(i,k)*3,h=clocks[k];
      for(const j of [0,1])sheet.sites[a+j]={leak:1-(1-g.leak)*h*h,
        edges:[edge(a+1-j,0),edge(a+j,-.135*h*h,a+2)]};
      sheet.sites[a+2]={leak:1-.22*h,edges:[edge(a,.22*h,a),edge(a+1,.22*h,a+1)]};
    }
  }
  s.ids.forEach(mount);
  const control=m.cascade?cascade(g,s,L,cut):null;
  const active=b=>!off.has(Math.floor(b.a/L))&&!off.has(Math.floor(b.b/L));
  const ux=new Float64Array(n*L),uy=ux.slice(),mass=ux.slice();
  function propagate(forcing){
    ux.fill(0);uy.fill(0);mass.fill(0);
    // Control only. Keep the mean decay adjustment of each layer while
    // denying spatially selective compensation within that layer.
    const shared=cut.pooled?Array(L).fill(0):null;
    if(shared)for(const i of s.ids)for(let k=0;k<L;k++)
      shared[k]+=Math.tanh(3*s.cells[site(i,k)].load)/s.ids.length;
    for(const b of s.bonds){
      if(!active(b))continue;
      const h=clocks[b.a%L],j=3*b.b;
      // The pressure in the connection cannot traverse two bonds per tick.
      b.x+=h*.8*(s.p[j]-b.x);b.y+=h*.8*(s.p[j+1]-b.y);
      const angle=cut.straight?0:m.stretch*b.bend;
      const c=Math.cos(angle),d=Math.sin(angle);
      const gate=cut.uniform?.5:b.gain;
      const f=m.transport*gate*h/8;
      ux[b.a]+=f*(b.x*c-b.y*d);uy[b.a]+=f*(b.x*d+b.y*c);mass[b.a]+=f;
    }
    const ports=[];
    for(const i of s.ids)if(!off.has(i))for(let k=0;k<L;k++){
      const a=site(i,k),w=s.cells[a].omega*clocks[k],j=3*a;
      if(m.pump){
        // The receptor gain alone cannot revive quiet tissue between ports.
        // Adjust the local pressure decay itself with the slower load trace.
        const h=clocks[k],load=s.cells[a].load-(s.cells[a].damping??0);
        const leak=1-(1-g.leak)*h*h+m.pump*h*(shared?shared[k]:Math.tanh(3*load));
        sheet.sites[j].leak=leak;sheet.sites[j+1].leak=leak;
      }
      sheet.sites[j].edges[0].gain=-w;sheet.sites[j+1].edges[0].gain=w;
      ports.push([j,ux[a]-mass[a]*s.p[j]],[j+1,uy[a]-mass[a]*s.p[j+1]]);
    }
    s.p=step(sheet,s.p,forcing?[...ports,...forcing]:ports);
  }
  function adapt(old){
    const strain=new Float64Array(n*L),count=strain.slice(),torque=strain.slice();
    for(const b of s.bonds){
      if(!active(b))continue;
      const a=b.a,j=3*a,x=s.p[j],y=s.p[j+1];
      const scale=.025+Math.hypot(x,y)*Math.hypot(b.x,b.y);
      const cross=(b.x*y-b.y*x)/scale;
      const align=(b.x*x+b.y*y)/scale;
      const tension=Math.hypot(x,y)-Math.hypot(b.x,b.y);
      const load=cut.noPhase?tension:tension+m.twist*cross;
      const stress=b.bend-b.rest;
      // Compare an arriving pressure with a persistent local prediction.
      const err=Math.hypot(x-b.x,y-b.y);
      const improvement=Math.hypot(x-old[j],y-old[j+1])-err;
      strain[a]+=err;count[a]++;torque[a]+=cross;
      b.bend=limit(b.rest+m.retention*stress+(1-m.retention)*load);
      if(cut.frozen)continue;
      const cell=s.cells[a];
      b.credit+=m.gland*(limit(improvement)-b.credit);
      const factor=control?control.rate(a):1;
      const rate=m.rate*factor*(.25+Math.abs(cell.error-err));
      if(!cut.elastic)b.rest=limit(b.rest+m.creep*factor*Math.sign(stress)*
        Math.max(0,Math.abs(stress)-m.yieldStrain));
      // Local release, plastic rest and a lagged correlation. No border labels.
      const target=.5+.48*Math.tanh(3*b.credit+align-2*Math.abs(b.bend)+cell.load);
      b.gain+=rate*(target-b.gain);
    }
    for(const i of s.ids)if(!off.has(i))for(let k=0;k<L;k++){
      const a=site(i,k),v=s.cells[a],size=Math.max(1,count[a]);
      v.error+=m.gland*(strain[a]/size-v.error);
      if(cut.frozen)continue;
      const pressure=Math.hypot(s.p[3*a],s.p[3*a+1]);
      if(cut.rider){
        // Per-observation derivative, available after the local reading.
        // Positive pressure slope reduces the next injection of energy.
        v.damping=cut.rider*m.slope*(pressure-Math.hypot(old[3*a],old[3*a+1]));
      }
      const factor=control?control.rate(a):1;
      v.load+=factor*m.gland*(m.target-pressure-v.load);
      v.gain=1+limit(v.gain-1+m.homeostasis*v.load);
      v.omega+=m.frequency*factor*(g.omega[i]-v.omega-.09*torque[a]/size);
    }
  }
  function grow(){
    const bids=[];
    for(let i=0;i<n;i++)if(!live.has(i)){
      const js=g.neighbors[i].filter(j=>live.has(j)&&!off.has(j));
      if(!js.length)continue;
      let error=0;
      const beats=[];
      for(let k=0;k<L;k++){
        let x=0,y=0,power=0;
        for(const j of js){
          const a=site(j,k),u=s.p[3*a],v=s.p[3*a+1];
          x+=u;y+=v;power+=Math.hypot(u,v);error+=s.cells[a].error;
        }
        beats.push((power-Math.hypot(x,y))/js.length);
      }
      const rank=(error/js.length+beats.reduce((a,b)=>a+b,0))/L+.022*g.tie[i];
      bids.push({i,rank,beats});
    }
    bids.sort((a,b)=>b.rank-a.rank);
    for(const {i,beats} of bids.slice(0,Math.min(g.births,g.budget-live.size))){
      bud(i);mount(i);s.events.push([i,s.t,beats[0],beats.at(-1)]);
    }
  }
  function advance(sample){
    const old=s.p;
    const forcing=[];
    if(!cut.deaf)sensors(sample).forEach((input,j)=>{
      for(let k=0;k<L;k++){
        const a=site(g.ports[j],k);
        forcing.push([3*a,g.drive*clocks[k]*s.cells[a].gain*Math.tanh(input)]);
      }
    });
    for(let k=0;k<g.substeps;k++)propagate(k===0?forcing:null);
    control?.tick();
    adapt(old);s.t++;
    if(s.t%g.period===0&&live.size<g.budget)grow();
    const [x,y,...lamps]=g.ports.slice(g.inputs.length).map(i=>{
      let value=0;
      for(let k=0;k<L;k++)value+=s.p[3*site(i,k)]/L;
      return value;
    });
    const byte=u=>Math.round(127.5*(1+Math.tanh(2*u)));
    const rgb=lamps.slice(0,6).map(byte),[pixel,contrast,phase]=lamps.slice(6);
    const line=Array.from({length:8},(_,k)=>byte(pixel+contrast*Math.cos(phase+k*Math.PI/4)));
    const diagnostics={};
    if(control){
      let total=0;
      for(const i of s.ids)for(let k=0;k<L;k++){
        const j=site(i,k)*3;
        total+=Math.abs(m.target-Math.hypot(s.p[j],s.p[j+1]));
      }
      diagnostics.deviation=total/(L*s.ids.length);
    }
    return {...diagnostics,speed:1.275*Math.tanh(Math.hypot(x,y)),heading:Math.atan2(y,x),
      ink:{rgb,line,id:s.t},xy:[x,y],size:live.size};
  }
  return {advance,save:()=>structuredClone(s)};
}
