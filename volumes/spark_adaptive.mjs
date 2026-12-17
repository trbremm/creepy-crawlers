// A single Spark scale stack with taps at three depths. The first two axes
// are signed sensory addresses. The third is age in observations.
import {develop as parent} from './partner_thump.mjs';
const zeros=n=>Array(n).fill(0);
const valid=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(Number.isFinite);
const clone=structuredClone;

export function recall(board,saved){
  const g=board.delay,r=board.recall,n=g.width,d=g.depth,m=r.ends.length+1;
  const mass=new Float64Array(n*d),joint=new Float64Array(n*n*d);
  const empty=()=>Array.from({length:n},()=>zeros(m));
  const s=saved?clone(saved):{prev:null,trail:[],loss:empty(),sum:zeros(n),
    count:zeros(n),last:null,episodes:[],ticks:0,rests:0};
  if(saved){
    const matrix=x=>Array.isArray(x)&&x.length===n&&x.every(a=>valid(a,m));
    if(!matrix(s.loss)||!valid(s.count,n)||!valid(s.sum,n)||s.last&&!matrix(s.last)||
       !Number.isSafeInteger(s.ticks)||s.ticks<0||!Number.isSafeInteger(s.rests)||s.rests<0||
       !(s.prev===null||s.prev.length===n/2&&s.prev.every(x=>x===null||Number.isFinite(x)))||
       s.trail.length>d||s.episodes.length>r.history||
       s.episodes.some(e=>!matrix(e.reads)||!valid(e.target,n)||!Number.isFinite(e.priority)||
         !Number.isSafeInteger(e.tick)))throw Error('Invalid recall state');
    for(const row of s.trail)for(const [x,a] of row)
      if(!Number.isInteger(x)||x<0||x>=n||!Number.isFinite(a)||a<=0||a>1)throw Error('Invalid history');
    for(const [a,rows] of [[mass,s.mass],[joint,s.joint]]){
      for(const [i,x] of rows){
        if(!Number.isInteger(i)||i<0||i>=a.length||!Number.isFinite(x)||x<=0)
          throw Error('Invalid delay site');
        a[i]=x;
      }
    }
    delete s.mass;delete s.joint;
  }
  function sparse(a){
    const rows=[];
    for(let i=0;i<a.length;i++)if(a[i])rows.push([i,a[i]]);
    return rows;
  }
  // Score only a forecast already emitted. Missing readings have target -1.
  function score(reads,target,rate,decay){
    let priority=0;
    for(let y=0;y<n;y++){
      if(target[y]<0)continue;
      let low=Infinity,high=0;
      for(let j=0;j<m;j++){
        const error=(reads[y][j]-target[y])**2;
        low=Math.min(error,low);high=Math.max(high,error);
        s.loss[y][j]=decay*s.loss[y][j]+rate*error;
      }
      priority+=high-low;
    }
    return priority;
  }
  function dream(mode='priority'){
    if(!['priority','uniform','none'].includes(mode))throw Error('Unknown rest');
    const pending=s.episodes,used=[];
    if(mode==='none'||!pending.length)return used;
    const size=Math.min(r.budget,pending.length);
    const chosen=mode==='priority'?[...pending].sort((a,b)=>b.priority-a.priority).slice(0,size):
      Array.from({length:size},(_,i)=>pending[Math.floor((i+.5)*pending.length/size)]);
    for(const e of chosen){
      score(e.reads,e.target,r.consolidation,1);
      used.push(e.tick);
    }
    s.rests++;
    // A replay cannot continually amplify its own evidence.
    s.episodes=[];
    return used;
  }
  function sense(p,cut={}){
    const now=[],active=[],target=Array(n).fill(-1);
    for(const [name,scales] of g.ports){
      const values=cut.disconnected||cut.sensor===name?null:name==='light'?(cut.eye?null:[p.light]):p.ports?.[name];
      scales.forEach((unit,j)=>{
        const i=now.length,x=values?.[j];
        now.push(Number.isFinite(x)?x:null);
        if(now[i]===null||s.prev?.[i]==null)return;
        const u=(x-s.prev[i])/unit;
        target[2*i]=target[2*i+1]=0;
        if(Math.abs(u)>g.threshold){
          const a=Math.min(1,Math.abs(u)),k=2*i+Number(u<0);
          active.push([k,a]);target[k]=a;
        }
      });
    }
    s.prev=now;s.ticks++;
    if(!cut.freeze&&!cut.noWrite){
      if(s.last){
        const priority=score(s.last,target,1,r.retention);
        s.episodes.push({reads:s.last,target,priority,tick:s.ticks});
        if(s.episodes.length>r.history)s.episodes.shift();
      }
      for(let i=0;i<n;i++)if(target[i]>=0){s.sum[i]+=target[i];s.count[i]++;}
      // Preserve the founder's common support for exact maximum parity.
      s.trail.forEach((row,z)=>{
        for(const [x,a] of row){
          const i=z*n+x;
          mass[i]+=a;
          for(const [y,b] of active)joint[i*n+y]+=a*b;
        }
      });
    }
    s.trail.unshift(active);
    if(s.trail.length>d)s.trail.pop();
    const reads=empty(),forecast=zeros(n);
    let band=1;
    s.trail.forEach((row,z)=>{
      if(z===r.ends[band-1])band++;
      for(const [x,a] of row){
        const i=z*n+x,k=a/(g.prior+mass[i]);
        for(let y=0;y<n;y++)reads[y][band]=Math.max(reads[y][band],k*joint[i*n+y]);
      }
    });
    for(let y=0;y<n;y++){
      const v=reads[y];
      v[0]=s.sum[y]/(s.count[y]||1);
      for(let j=2;j<m;j++)v[j]=Math.max(v[j],v[j-1]);
      let sum=0;
      const limit=cut.shortOnly?2:m;
      const min=Math.min(...s.loss[y].slice(0,limit));
      for(let j=0;j<limit;j++){
        const w=Math.exp(-r.inverseTemp*(s.loss[y][j]-min));
        sum+=w;forecast[y]+=v[j]*w;
      }
      forecast[y]=cut.maximum?v[m-1]:forecast[y]/sum;
      if(cut.memory||cut.delayMemory)forecast[y]=0;
    }
    s.last=reads;
    return {forecast,reads,target};
  }
  return {sense,dream,save:()=>({...clone(s),mass:sparse(mass),joint:sparse(joint)})};
}

// Directional gain lives on the 107 material bonds. Local strain spreads
// only to bonds with a common endpoint. The old brake stays authoritative.
export function develop(board,saved){
  const {adaptive,...base}=saved??{},g=board.delay,m=board.muscle;
  const sheet=recall(board,adaptive?.sheet);
  let body=parent(board,saved?base:undefined);
  const xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b])=>{
    const x=xyz[b][0]-xyz[a][0],y=xyz[b][1]-xyz[a][1],l=Math.hypot(x,y)||1;
    return [x/l,y/l];
  });
  const neighbours=board.bonds.map(([a,b],i)=>board.bonds.flatMap(([u,v],j)=>
    i!==j&&(a===u||a===v||b===u||b===v)?[j]:[]));
  let strain=adaptive?clone(adaptive.strain):zeros(axes.length);
  if(!valid(strain,axes.length)||strain.some(x=>Math.abs(x)>1))throw Error('Invalid effort');
  return {
    save:()=>({...body.save(),adaptive:{sheet:sheet.save(),strain:strain.slice()}}),
    dream:sheet.dream,
    sense(p,cut={}){
      const {forecast}=sheet.sense(p,cut);
      if(!cut.unplugDelay&&forecast.some(x=>x>0)){
        const state=body.save();
        forecast.forEach((v,i)=>{if(cut.muteSite!==i)state.bend[g.sites[i]]+=g.coupling*v;});
        body=parent(board,state);
      }
      const o=body.sense(p,cut),roll=p.ports?.applied_roll,v=p.ports?.velocity;
      if(!cut.freeze&&!cut.noWrite&&!cut.disconnected&&!['velocity','applied_roll'].includes(cut.sensor)
        &&valid(roll,2)&&valid(v,2)){
        const effort=Math.hypot(...roll);
        strain=axes.map(([x,y],i)=>{
          const a=neighbours[i],mean=a.reduce((s,j)=>s+strain[j],0)/(a.length||1);
          const projection=effort?(x*roll[0]+y*roll[1])/effort:0;
          const returned=Math.abs(x*v[0]+y*v[1])/board.body.drive;
          const pressure=Math.tanh(2*(Math.abs(projection)-returned))*projection**2;
          return strain[i]+m.rate*(pressure-strain[i])+m.spread*(mean-strain[i]);
        });
      }
      const u=Math.cos(o.heading),w=Math.sin(o.heading);
      let sum=0,total=0;
      axes.forEach(([x,y],i)=>{
        const alignment=(x*u+y*w)**2;
        sum+=alignment*strain[i];total+=alignment;
      });
      const gain=cut.fixedEffort?1:Math.exp(m.gain*sum/(total||1));
      const speed=o.speed*gain;
      return {...o,actions:{...o.actions,roll:[speed,o.heading]},speed,forecast,
        effort:{gain,original:o.speed}};
    }
  };
}
