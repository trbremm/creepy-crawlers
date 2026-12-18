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
    const ink=new Uint8Array(n);
    for(let i=0;i<n;i++)if(field[i]>t||field[i]===t&&budget-->0)ink[i]=1;
    return ink;
  }
  return {dab,print};
}

export function run({board,saved,graph,mode,seed,steps=48,scale=16,revision=1}){
  const pupil=artist(board,saved,{power:true});
  const hand=pupil.pair;
  const w=(Math.max(...graph.xy.map(p=>p[0]))+3)*scale;
  const h=(Math.max(...graph.xy.map(p=>p[1]))+3)*scale;
  const {dab,print}=raster(w,h);
  const base=new Uint16Array(w*h),pins=new Uint8Array(w*h);
  const nib=pupil.modes(pupil.modes([.4,.8,.8,.4]),true);
  for(const path of graph.paths)for(let k=1;k<path.length;k++){
    const [x,y]=graph.xy[path[k-1]], [u,v]=graph.xy[path[k]];
    for(let j=0;j<=2*scale;j++){
      const t=j/(2*scale),a=(1+x+t*(u-x))*scale,b=(1+y+t*(v-y))*scale;
      dab(base,a,b,scale*.26*nib[Math.min(3,Math.floor(4*t))]);
      pins[Math.round(b)*w+Math.round(a)]=1;
    }
  }
  const budget=base.reduce((s,v)=>s+Number(v>0),0);
  const D=base.slice(),E=base.slice(),all=base.slice(),snap=[],log=[];
  const pack=x=>deflateSync(x).toString("base64");
  function record(t){
    const mask=print(all,budget);
    snap.push({t,ink:pack(mask)});
  }
  record(0);
  let state=seed;
  for(let t=1;t<=steps;t++){
    const phase=((state=(1664525*state+1013904223)>>>0)/4294967296-.5)*Math.PI/8;
    const role=mode==="soloD"?"D":mode==="soloE"?"E":t%2?"D":"E";
    const own=role==="D"?D:E,partner=role==="D"?E:D;
    const q=propose(print(own,budget),w,role,phase,hand,revision>=3);
    const branches=q.rays?q.rays.map((r,j)=>({...q,a:q.a+j*2*Math.PI/3,l:0,r})):[q];
    for(const branch of branches){
    const {x,y,a,l,r}=branch,L=l+r;
    const cos=Math.cos(a),sin=Math.sin(a);
    const send=mode==="both"||mode==="shift"||mode===role+"to"+(role==="D"?"E":"D");
    const pad=revision===1?1.5:scale*.18;
    const radius=revision>=3?scale*.145:scale*(role==="D"?.12:.095);
    for(let i=0;i<=2*(L+2*pad);i++){
      const s=i/(L+2*pad)/2,dx=i*.5-pad-l;
      const bow=Math.sin(Math.PI*s)*Math.min(4,L*.07)*(role==="D"?1:-1);
      const px=x+cos*dx-sin*bow,py=y+sin*dx+cos*bow;
      const size=radius*(.86+.25*Math.sin(Math.PI*s));
      dab(own,px,py,size);dab(all,px,py,size);
      if(send)dab(partner,mode==="shift"?w-1-px:px,py,size);
    }
    }
    log.push(q);
    if([8,24,steps].includes(t))record(t);
  }
  return {w,h,budget,pins:pack(pins),snap,log};
}
