import {territory} from '../escher/territory.mjs';
import {ask,turns,select} from './wing_inquiry.mjs';
import {artist} from '../volumes/artist_pair.mjs';
import {propose} from '../davinci/paper_graph.mjs';
import {deflateSync} from 'node:zlib';

// Union by highest pressure-normalized coverage. Refill to the same
// exact count after each new stroke, counting overlaps just once.
function raster(w,h){
  const n=w*h;
  function dab(field,x,y,r){
    for(let b=Math.max(0,Math.floor(y-r));b<=Math.min(h-1,y+r);b++)
      for(let a=Math.max(0,Math.floor(x-r));a<=Math.min(w-1,x+r);a++){
        const v=1-((x-a)**2+(y-b)**2)/(r*r);
        if(v>0)field[b*w+a]=Math.max(field[b*w+a],1+Math.round(v*4094));
      }
  }
  function print(field,budget){
    const hist=new Int32Array(4096);
    for(const v of field)hist[v]++;
    let t=4095;
    while(t>0&&hist[t]<budget)budget-=hist[t--];
    if(!t)throw Error("paper exhausted");
    print.threshold=t;
    const ink=new Uint8Array(n);
    for(let i=0;i<n;i++)if(field[i]>t||field[i]===t&&budget-->0)ink[i]=1;
    return ink;
  }
  return {dab,print};
}

// The guide locates fine ink surrounded by open paper. It has no pen.
// Ask on the preceding actual impression, without a view of the grader.
function question(ink,w,mirror){
  const n=ink.length,strip=new Uint8Array(n),answer=new Uint8Array(n);
  for(let i=2;i<n-2;i++)strip[i]=ink[i-2]+ink[i-1]+ink[i]+ink[i+1]+ink[i+2];
  for(let i=w*2;i<n-w*2;i++)if(ink[i]){
    const density=strip[i-2*w]+strip[i-w]+strip[i]+strip[i+w]+strip[i+2*w];
    if(density<12){
      const at=mirror?i+w-1-2*(i%w):i;
      for(const j of [at-w,at-1,at,at+1,at+w])answer[j]=Math.max(answer[j],12-density);
    }
  }
  return answer;
}

function tileQuestion(mask,w,wrong,relational){
  function separates(x,y){
    // How many separate paper neighbours touch the tile through
    // a side? Flood only the ring. Never inspect a whole print cell.
    const empty=new Set(),sides=[];
    for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(a||b){
      let count=0;
      for(let j=0;j<4;j++)for(let i=0;i<4;i++)count+=mask[(y+4*b+j)*w+x+4*a+i];
      const id=5*b+a;
      if(count<6)empty.add(id);
      if(!a||!b)sides.push(id);
    }
    function visit(id){
      if(empty.delete(id))for(const d of [1,-1,5,-5])visit(id+d);
    }
    let groups=0;
    for(const id of sides)if(empty.has(id)){visit(id);groups++;}
    return groups>=2;
  }
  const requests=[],donors=[];
  for(let y=0;y+4<=mask.length/w;y+=4)for(let x=0;x+4<=w;x+=4){
    let n=0;
    for(let b=0;b<4;b++)for(let a=0;a<4;a++)n+=mask[(y+b)*w+x+a];
    const start=y*w+(wrong?w-x-4:x);
    if(n===5&&(!relational||separates(x,y)))requests.push(start);
    if(n>=8)donors.push(start);
  }
  return {requests,donors};
}

// The hand chooses one pressure change per tile on the current drawing.
function exchange({requests,donors},ink,field,pins,w){
  const count3=new Uint8Array(ink.length);
  const cell=i=>i-i%w%3-Math.floor(i/w)%3*w;
  for(let i=0;i<ink.length;i++)if(ink[i])count3[cell(i)]++;
  function rank(tiles,give){
    const choices=[];
    for(const start of tiles){
      let pick=-1;
      for(let b=0;b<4;b++)for(let a=0;a<4;a++){
        const i=start+b*w+a;
        if(!field[i]||!!ink[i]!==give||pins[i])continue;
        if(give&&count3[cell(i)]<=3)continue;
        if(pick<0||(give?field[i]<field[pick]:field[i]>field[pick]))pick=i;
      }
      if(pick>=0)choices.push(pick);
    }
    return choices.sort((i,j)=>give?field[i]-field[j]:field[j]-field[i]);
  }
  const sources=rank(donors,true),targets=rank(requests,false);
  let n=0;
  for(const i of sources){
    if(n===targets.length)break;
    if(count3[cell(i)]<=3)continue;
    count3[cell(i)]--;
    ink[i]=0;ink[targets[n++]]=1;
  }
  return n;
}

// Estimate room in each prospective child with distances to the old
// ink and the two proposed rays. The hand still sets the cost.
function forecast(mode,t,steps){
  return (options,region,d,w)=>{
    const room=options.map(({x,y,a})=>{
      const radii=[0,0,0],u=Math.cos(a),v=Math.sin(a);
      for(const i of region){
        const dx=i%w-x,dy=Math.floor(i/w)-y;
        const p=u*dy-v*dx,q=-.5*p-.8660254037844386*(u*dx+v*dy),r=-p-q;
        const j=p>=0&&q<=0?0:q>=0&&r<=0?1:2;
        const dist=j===0?Math.min(p,-q):j===1?Math.min(q,-r):Math.min(r,-p);
        radii[j]=Math.max(radii[j],Math.min(d[i]/3,dist));
      }
      return Math.min(...radii);
    });
    let best=Infinity,proposal;
    options.forEach((op,j)=>{
      const clearance=room[mode==="wrong"?(j+4)%8:j];
      const active=!mode.startsWith("free")&&(mode!=="last"||t===steps);
      const cost=op.cost/(active?(1+clearance)**2:1);
      if(cost<best){best=cost;proposal={...op,clearance,room};}
    });
    return proposal;
  };
}

export function run({board,saved,graph,mode,seed,steps=48,scale=16,revision=1,router,schedule,routing}){
  const pupil=artist(board,saved,{power:true});
  const hand=pupil.pair;
  const gate=router?artist(routing??board,router,{raw:true,equal:revision===12,motor:mode==="motor",split:mode==="split"}):null;
  const w=(Math.max(...graph.xy.map(p=>p[0]))+3)*scale;
  const h=(Math.max(...graph.xy.map(p=>p[1]))+3)*scale;
  const {dab,print}=raster(w,h);
  const floor=new Uint16Array(w*h);
  const base=new Uint16Array(w*h),pins=new Uint8Array(w*h);
  const nib=pupil.modes(pupil.modes([.4,.8,.8,.4]),true);
  for(const path of graph.paths)for(let k=1;k<path.length;k++){
    const [x,y]=graph.xy[path[k-1]], [u,v]=graph.xy[path[k]];
    for(let j=0;j<=2*scale;j++){
      const t=j/(2*scale),a=(1+x+t*(u-x))*scale,b=(1+y+t*(v-y))*scale;
      dab(base,a,b,scale*.26*nib[Math.min(3,Math.floor(4*t))]);
      if(revision>=5)dab(floor,a,b,scale*.16);
      pins[Math.round(b)*w+Math.round(a)]=1;
    }
  }
  let budget=base.reduce((s,v)=>s+Number(v>0),0);
  if(revision>=5)for(let i=0;i<base.length;i++)if(base[i])base[i]=Math.max(base[i],floor[i]);
  const initial=budget;
  const D=base.slice(),E=base.slice(),all=base.slice(),snap=[],log=[];
  const pack=x=>deflateSync(x).toString("base64");
  let impression=print(all,budget);
  function record(t){
    const mask=impression;
    snap.push({t,ink:pack(mask),...(revision>=10?{budget}:{})});
  }
  record(0);
  let state=seed;
  for(let t=1;t<=steps;t++){
    const phase=((state=(1664525*state+1013904223)>>>0)/4294967296-.5)*Math.PI/8;
    const role=mode==="soloD"?"D":mode==="soloE"?"E":mode.endsWith("4")?((t-1)&4?"E":"D"):t%2?"D":"E";
    const own=role==="D"?D:E,partner=role==="D"?E:D;
    const guided=revision===6&&!mode.startsWith("free");
    const weak=guided?question(impression,w,mode==="wrong"):null;
    const shock=revision>=10&&t>24;
    if(shock&&t===25){
      budget=Math.floor(initial/2);
      impression=print(all,budget);
      record(24.5);
    }
    const proof=shock?options=>{
      let route,signals,reading,local;
      const school=revision>=12&&mode==="school";
      if(revision>=12){
        local=options.reduce((a,b)=>a.cost<=b.cost?a:b);
        const area=territory(impression,w,local.x,local.y);
        signals={area,span:Math.min(...local.rays)};
        if(revision>=13){
          signals.pressure=print.threshold;
        }
        if(!school&&revision>=13){
          if(schedule)route=schedule[t-25];
          else {
            const key=mode==="span"?"span":"area";
            const scale=(name,raw)=>revision===13?raw:(signals[name]-router.units[name][0])/router.units[name][1];
            const x=scale(key,key==="span"?signals.span/16:area/256);
            const [drawDrive]=gate.pair(scale("pressure",(4095-signals.pressure)/512),1);
            const [consult]=gate.pair(x,1,1,2);
            reading=[drawDrive,consult];
            route=drawDrive<=0?"rest":consult>0?"up":"local";
          }
          if(route!=="up")return {...local,signals,reading,route,rest:route==="rest"};
        }else if(!school){
          reading=gate?.pair(mode==="span"?signals.span/16:area/256,1);
          if(schedule)route=schedule[t-25];
          else {
            const [here,up]=reading;
            route=Math.max(here,up)<=0?"rest":here>=up?"local":"up";
          }
          if(route!=="up")return {...local,signals,reading,route,rest:route==="rest"};
        }
      }
      const samples=[];
      const before=turns(impression,w);
      const answers=options.map(op=>{
        const field=all.slice();
        draw(op,field);
        const mask=print(field,budget);
        exchange(tileQuestion(mask,w,false,true),mask,field,pins,w);
        if(school)samples.push(pack(mask));
        return ask(before,turns(mask,w),revision<12&&t===25);
      });
      if(revision>=12){
        if(mode==="misdirect")answers.push(...answers.splice(0,4));
        const {pick}=select(options,answers,"flat");
        if(school)return {...local,signals,examples:[pack(impression),samples[options.indexOf(local)],samples[pick]]};
        return {...options[pick],signals,reading,route,pick};
      }
      const {pick,scores}=select(options,answers,mode);
      // A ninth candidate leaves the current impression untouched.
      // Cut receives no evidence against the hand's usual proposal.
      const rest=revision===11&&(mode==="clock"?t>32:mode!=="cut"&&scores[pick]<=0);
      return {...options[pick],pick,scores,answers,...(revision===11?{rest}:{})};
    }:null;
    const q=propose(revision>=6?impression:print(own,budget),w,role,phase,hand,revision>=3,revision===9?forecast(mode,t,steps):proof,shock);
    function draw(q,field){
    const branches=q.rays?q.rays.map((r,j)=>({...q,a:q.a+j*2*Math.PI/3,l:0,r})):[q];
    for(const branch of branches){
    const {x,y,a,l,r}=branch,L=l+r;
    const cos=Math.cos(a),sin=Math.sin(a);
    const send=mode==="both"||mode==="shift"||mode===role+"to"+(role==="D"?"E":"D");
    const pad=revision===1?1.5:scale*.18;
    const radius=revision===4?scale*.17:revision>=3?scale*.145:scale*(role==="D"?.12:.095);
    for(let i=0;i<=2*(L+2*pad);i++){
      const s=i/(L+2*pad)/2,dx=i*.5-pad-l;
      const bow=Math.sin(Math.PI*s)*Math.min(4,L*.07)*(role==="D"?1:-1);
      const px=x+cos*dx-sin*bow,py=y+sin*dx+cos*bow;
      const size=revision===4?radius:radius*(.86+.25*Math.sin(Math.PI*s));
      dab(field,px,py,size);
      if(revision>=10)continue;
      dab(own,px,py,size);
      if(send)dab(partner,mode==="shift"?w-1-px:px,py,size);
    }
    }
    }
    if(revision>=13&&q.rest){
      log.push(q);
      if(t===32||t===steps)record(t);
      continue;
    }
    if(!q.rest)draw(q,all);
    // The active artist changes pressure, leaving the underlying
    // stroke locations intact. Recompute from scratch to avoid buildup.
    if(guided){
      const pressure=all.slice();
      for(let i=0;i<pressure.length;i++)if(pressure[i]&&weak[i])
        pressure[i]=Math.min(4095,pressure[i]+weak[i]*160);
      impression=print(pressure,budget);
    }else impression=print(all,budget);
    if(revision>=10||revision>=7&&revision<=8&&!mode.startsWith("free")&&(mode!=="last"||t===steps)){
      const message=tileQuestion(impression,w,mode==="wrong",revision===8||revision>=10);
      q.transfers=exchange(message,impression,all,pins,w);
    }
    if(revision>=10&&impression.reduce((s,p)=>s+p,0)!==budget)throw Error("budget drift");
    log.push(q);
    if((revision>=10&&t===32)||[8,24,steps].includes(t))record(t);
  }
  return {w,h,budget,pins:pack(pins),snap,log};
}
