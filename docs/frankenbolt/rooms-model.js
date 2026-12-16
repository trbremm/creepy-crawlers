// Browser port of nursery/life.py and sphero/rocking.py. Units are SI inside the plant.
// Rooms use cm. Keep the world out of the three prediction functions.
const BoltRooms = (() => {
  const copy = o => JSON.parse(JSON.stringify(o));
  const clamp = (x,lo,hi) => Math.max(lo,Math.min(hi,x));
  const tile = x => Math.round(clamp(x,-12,12))+12;
  const room = () => ({lamp:12,power:480,tiles:Array(25).fill('plain'),delay:false,missing:false,passive:false});
  const memory = () => ({all:[0,0],'-1':[0,0],0:[0,0],1:[0,0]});
  const birth = () => ({
    id:Date.now().toString(36), age:0, gen:0, plant:[0,0,0,0,0,0], drive:-1,
    prior:0, light:null, pending:null, kind:'pooled', mem:memory(), previous:null,
    shadow:null, history:[], events:[], noise:17
  });
  const key = (kind,r) => kind==='pooled'?'all':kind==='lag'?r.prior:r.accepted;
  const predict = (kind,m,r) => m[key(kind,r)][1];
  function learn(kind,m,r){
    const pair=m[key(kind,r)];
    pair[1]+=(r.delta-pair[1])/++pair[0];
  }
  function note(s,text){
    s.events.unshift({age:s.age,text});
    s.events.length=Math.min(40,s.events.length);
  }
  function rows(s){return s.history.filter(r=>r.delta!=null&&r.accepted)}
  function propose(s,kind){
    const data=rows(s);
    if(s.shadow||data.length<8||kind===s.kind)return false;
    const base=memory(), trial=memory();
    for(const r of data.slice(0,-4)){
      learn(s.kind,base,r);
      learn(kind,trial,r);
    }
    const test=data.slice(-4);
    const loss=(k,m)=>test.reduce((v,r)=>v+Math.abs(r.delta-predict(k,m,r)),0)/4;
    const replay=[loss(s.kind,base),loss(kind,trial)];
    test.forEach(r=>learn(kind,trial,r));
    s.shadow={kind,trial,base:copy(s.mem),replay,n:0,loss:[0,0],left:0};
    note(s,'Testing '+names[kind]+' on the same movements.');
    return true;
  }
  const eligible = t => t&&t.n>=8&&t.left>=2&&t.n-t.left>=2&&t.replay[1]<t.replay[0]&&t.loss[1]<t.loss[0];
  function change(s,restore=false){
    const t=s.shadow;
    if(restore ? (t||!s.previous) : !eligible(t))return;
    const old={kind:s.kind,mem:s.mem};
    const next=restore?s.previous:{kind:t.kind,mem:t.trial};
    s.previous=old;
    s.mem=next.mem;
    s.kind=next.kind;
    s.gen++;
    s.shadow=null;
    note(s,(restore?'Restored ':'Adopted ')+names[s.kind]+(restore?'.':
      ' · '+t.n+' moves, error '+t.loss.map(v=>(v/t.n).toFixed(2)).join(' → ')+' lx.'));
  }
  const names={pooled:'one average',signed:'direction memory',lag:'previous direction'};
  function lighting(w,x){
    return Math.max(0,w.power-15*Math.abs(x-w.lamp)-(w.tiles[tile(x)]==='shade'?120:0));
  }
  function move(s,w,r){
    let [x,v,rim,q,omega,m]=s.plant;
    const dt=.005, mass=.18, shell=.099, radius=.0365, f=4*Math.PI;
    r.samples=[];
    for(let i=0;i<160;i++){
      const motor=i<60?30*r.accepted:0;
      m+=(motor/255-m)*(-Math.expm1(-dt/.09));
      const torque=.024*m;
      omega+=dt*(-f*f*Math.sin(q)-.2*f*omega-torque/.00012);
      q+=dt*omega;
      rim+=dt*(torque/radius-.017*rim/radius)/shell;
      v=Math.sign(v)*Math.max(0,Math.abs(v)-.012*9.81*dt);
      const here=tile(100*x), grip=w.tiles[here]==='ice' ? .018 : .45;
      const cap=grip*mass*9.81*dt;
      const impulse=clamp((rim-v)/(1/mass+1/shell),-cap,cap);
      v+=impulse/mass;
      rim-=impulse/shell;
      const next=x+dt*v;
      if(w.tiles[tile(100*next)]==='stop' && tile(100*next)!==here){
        v=rim=0;
        r.stopped=true;
      }else if(Math.abs(next)>.12){
        x=clamp(next,-.12,.12);
        v=rim=0;
        r.stopped=true;
      }else x=next;
      if(i%20===19){
        // Browser-specific seeded jitter. The Python nursery uses MT19937.
        s.noise=(Math.imul(s.noise,1664525)+1013904223)>>>0;
        const lux=lighting(w,x*100)+(s.noise/4294967296-.5)*.5;
        r.samples.push(w.missing?null:Math.max(0,Math.round(lux*1000)/1000));
      }
    }
    s.plant=[x,v,rim,q,omega,m];
    r.x=x*100;
  }
  function tick(s,w){
    // Repeating output of the nursery's verified four-cell clock.
    if(s.age%4===0)s.drive*=-1;
    const r={age:++s.age,prior:s.prior,requested:s.drive,accepted:w.passive?0:s.drive,gen:s.gen};
    const t=s.shadow;
    r.forecast=predict(s.kind,s.mem,r);
    if(t)r.trial=predict(t.kind,t.trial,r);
    move(s,w,r);
    s.prior=r.accepted;
    const end=r.samples.at(-1);
    r.light=w.delay?s.pending:end;
    s.pending=end;
    r.delta=r.light==null||s.light==null?null:r.light-s.light;
    s.light=r.light;
    if(r.delta!=null){
      r.error=r.delta-r.forecast;
      learn(s.kind,s.mem,r);
      if(t&&r.accepted){
        t.loss[0]+=Math.abs(r.delta-predict(s.kind,t.base,r));
        t.loss[1]+=Math.abs(r.delta-r.trial);
        t.n++;
        if(r.accepted<0)t.left++;
      }
    }
    s.history.push(r);
    if(s.history.length>160)s.history.shift();
    return r;
  }
  return {birth,room,tick,propose,change,eligible,rows,copy,lighting,tile,note,names};
})();
if(typeof module!=='undefined')module.exports=BoltRooms;
