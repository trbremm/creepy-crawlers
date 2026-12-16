import {develop as survival} from './aster_survival.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const norm=x=>Math.hypot(...x);
const zeros=n=>Array(n).fill(0);
const scaled=x=>x.map(v=>v/Math.sqrt(1+dot(x,x)));
const clamp=x=>Math.max(-1,Math.min(1,x));
const widths=[4,2,8,12,5];
const bud=n=>({fast:zeros(n),slow:zeros(n),gain:0,variance:0});
const surface=()=>({base:0,support:0,buds:widths.map(bud),organ:null});
const finite=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(Number.isFinite);
function valid(s){
  const k=s?.organ?.k;
  return s&&Number.isFinite(s.base)&&Number.isSafeInteger(s.support)&&s.support>=0&&
    (s.organ===null||(Number.isInteger(k)&&k>=0&&k<widths.length&&finite(s.organ.axis,widths[k])))&&
    s.buds?.length===widths.length&&s.buds.every((b,i)=>finite(b.fast,widths[i])&&
    finite(b.slow,widths[i])&&Number.isFinite(b.gain)&&Number.isFinite(b.variance)&&b.variance>=0);
}


import {deform,senseField} from './aster_receptors.mjs';


const unit=v=>{const d=norm(v);return d?v.map(t=>t/d):[1,0,0,0];};
function transform(name,[a,b,c,d]){
  switch(name){
    case 'plane':return unit([a+c,b+d,c-d,1]);
    case 'circle':return unit([Math.cos(2*(a+b)),Math.sin(2*(a+b)),
      Math.cos(2*(c-d)),Math.sin(2*(c-d))]);
    case 'product':return unit([a*c-b*d,a*d+b*c,a*b-c*d,.15]);
    default:throw Error('map');
  }
}

// Every question at a site sees the same bank. Independent substitutes
// receive fresh projections of the original sensation at every child.
export function bank(g,independent=false){
  let z=g.seed;
  const draw=()=>unit(zeros(g.inputs).map(()=>((z=(Math.imul(z,1664525)+1013904223)>>>0)/2147483648)-1));
  const projection=()=>[draw(),draw(),draw(),draw()];
  const root=projection(),nodes=[];
  function expand(parent,path,depth){
    if(depth===g.depth)return;
    for(const map of g.maps){
      const name=path?path+'/'+map:map;
      const i=nodes.push({parent,name,map,axes:parent>=0&&independent?projection():null})-1;
      expand(i,name,depth+1);
    }
  }
  expand(-1,'',0);
  return {nodes,read(x){
    const inputs=root.map(axis=>dot(axis,x)),out=[];
    for(const {axes,parent,map} of nodes)
      out.push(transform(map,axes?axes.map(axis=>dot(axis,x)):parent<0?inputs:out[parent]));
    return out;
  }};
}

export const fresh=nodes=>({old:surface(),pick:-1,readers:nodes.map(()=>({gain:0,w:zeros(4)}))});
export const response=(s,f,g,k=s.pick)=>k<0?0:g.signal*dot(f[k],s.readers[k].w);
export function choose(s,nodes,flat=false){
  let best=-1,high=0;
  nodes.forEach(({parent},i)=>{
    if((!flat||parent<0)&&s.readers[i].gain>high){
      best=i;
      high=s.readers[i].gain;
    }
  });
  return best;
}
export function update(s,f,y,board,nodes,flat=false){
  const g=board.atlas,base=s.old.base;
  for(let k=0;k<f.length;k++){
    const r=s.readers[k],err=y-clamp(base+response(s,f,g,k));
    r.gain=board.receptors.retention*r.gain+(y-base)**2-err**2;
    for(let i=0;i<4;i++)r.w[i]=clamp(r.w[i]+g.rate*g.signal*err*f[k][i]);
  }
  if(s.old.support+1>=board.receptors.support)s.pick=choose(s,nodes,flat);
}
export function develop(board,saved){
  const {atlasSites,...base}=saved??{};
  const g=board.receptors,n=board.bonds.length,xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>[0,1].map(k=>(xyz[b][k]-xyz[a][k])/l));
  const maps=bank(board.atlas),alt=bank(board.atlas,true);
  const initial=maps.nodes;
  const validChart=s=>valid(s.old)&&Number.isInteger(s.pick)&&s.pick>=-1&&s.pick<initial.length&&
    s.readers?.length===initial.length&&s.readers.every(r=>finite(r.w,4)&&Number.isFinite(r.gain));
  const sites=saved?structuredClone(atlasSites):axes.map(()=>[0,1,2].map(()=>fresh(initial)));
  if(sites?.length!==n||sites.some(pair=>pair.length!==3||!pair.every(validChart)))
    throw Error('invalid receptors');
  let core=survival(board,saved?base:undefined), prior=saved?base:core.save();
  return {save:()=>({...core.save(),atlasSites:structuredClone(sites)}),
    sense(sample,cut={}){
      const {replay,...r}=core.sense(sample,{...cut,record:true});
      const next=core.save(),events=[],observations=[];
      let pressure=0;
      if(replay){
        const {key,face,read,target}=replay;
        const matches=prior.survival.sleep.filter(h=>h.away&&
          dot(key,h.key)/dot(key,key)>=board.resonance.return_at);
        if(matches.length!==r.wakes.length)throw Error('wrong trace');
        const projections=matches.map(h=>dot(h.direction,key));
        const body=[...prior.aster.last,...sample.ports.applied_roll].map(x=>x/board.body.drive);
        const phase=prior.glands[0].phase-prior.glands[1].phase;
        const allowed=[0,1,2,3,4];
        for(let i=0;i<n;i++){
          const [a,b]=board.bonds[i],axis=axes[i];
          const local=[dot(body.slice(0,2),axis),dot(body.slice(2),axis)];
          const inside=[Math.tanh(prior.bend[i]),prior.familiar[i],prior.aster.fast[i],
            prior.aster.slow[i],Math.sin(phase),Math.cos(phase),
            ...prior.glands.map(h=>Math.tanh(5*(h.fluid[a]+h.fluid[b])))];
          const recall=read[i]*dot(face[i],key);
          const effects=matches.map((h,m)=>read[i]*h.amplitude[i]*projections[m]);
          // One observation per sensation, even for simultaneous returns.
          // Credit is evaluated for the joint omission of all waking traces.
          const effect=effects.reduce((s,x)=>s+x,0);
          const rel=[local[1]-local[0],Math.tanh(10*recall),Math.tanh(10*effect),
            Math.tanh(10*(recall-effect)),Math.tanh(100*recall*effect)];
          const fields=[body,local,inside,[...body,...inside],rel].map(scaled);
          const count=matches.length?3:1;
          const x=scaled([...body,...local,...inside,rel[1],rel[2]]);
          const f=(cut.independent?alt:maps).read(x);
          const output=j=>response(sites[i][j],f,board.atlas);
          const force=cut.muteChart||cut.freeze?0:g.coupling*Math.tanh(
            output(0)+(count>1?output(1)*Math.tanh(10*effect):0));
          next.bend[i]-=next.seams.sign[i]*force;
          pressure+=Math.abs(force);
          const e=target[i]-recall,omitted=(e+effect)**2;
          const credit=(omitted-e**2)/(omitted+e**2+board.timing.floor);
          const y=[Math.tanh(5*target[i]),credit,Math.abs(credit)].slice(0,count);
          if(cut.record)observations.push({fields,x,y,picks:sites[i].slice(0,count).map(s=>s.pick)});
          if(!cut.freeze&&!cut.lock)for(let j=0;j<count;j++){
            const site=sites[i][j];
            update(site,f,y[j],board,initial,cut.rootsOnly);
            deform(site.old,fields,y[j],g,allowed);
          }
        }
        if(pressure)core=survival(board,next);
      }
      prior=next;
      return {...r,chart:{observations,pressure}};
    }};
}
