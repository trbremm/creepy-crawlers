// Gauss 790571140, volumes/power_cells.mjs. Added optional serializable wall state.
// Power diagram clipped to a rectangle, extruded to unit depth.
// A point belongs to the site minimizing squared distance minus weight.
function cell(box, sites, weights, i) {
  const [x,y]=sites[i];
  let poly=box;
  for(let j=0;j<sites.length;j++) {
    if(j===i) continue;
    const [u,v]=sites[j];
    const c=u*u+v*v-x*x-y*y+weights[i]-weights[j];
    const side=([a,b])=>2*((u-x)*a+(v-y)*b)-c;
    const next=[];
    for(let k=0;k<poly.length;k++) {
      const a=poly[k], b=poly[(k+1)%poly.length];
      const da=side(a), db=side(b);
      if(da<=0) next.push(a);
      if((da<0 && db>0)||(da>0 && db<0)) {
        const t=da/(da-db);
        next.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);
      }
    }
    poly=next;
  }
  return poly;
}

function area(poly) {
  return poly.reduce((sum,[x,y],i)=>{
    const [a,b]=poly[(i+1)%poly.length];
    return sum+x*b-y*a;
  },0)/2;
}

export function chambers({kind,offset=0}, mobility, state) {
  if(!['straight','junction','raw','local'].includes(kind) || !Number.isFinite(offset) ||
     Math.abs(offset)>.4 || (kind==='straight' && offset!==0))
    throw Error('unsupported pressure geometry');
  const h=Math.sqrt(3)/2, r=.45;
  const [x,y]=kind==='straight' ? [1.5,.5] : [h,h];
  const box=[[-x,-y],[x,-y],[x,y],[-x,y]];
  const sites=kind==='straight' ? [[-1,0],[1,0],[0,0]] :
    [[offset-r,0],[offset+r,0],[offset,r]];
  // A weight difference moves a face by delta/(2*site distance).
  // At the centred Y each gauge face has length sqrt(2)*h.
  const scale=[0,1,2].map(i=>{
    if(kind==='local') {
      const span=i===0 ? h+offset : h-offset;
      return r/Math.min(h,span);
    }
    return kind==='junction' ? r/h : 1;
  });
  let weights=state?.weights??[0,0,0];
  const polygons=()=>sites.map((_,i)=>cell(box,sites,weights,i));
  const rest=sites.map((_,i)=>area(cell(box,sites,[0,0,0],i)));
  return {
    sites,rest,polygons,
    reset(){weights.fill(0);},
    step(pressure) {
      // Only differences matter. Subtract the cavity's weight every turn.
      weights=weights.map((w,i)=>w+2*mobility*scale[i]*(pressure[i]-pressure[2]));
      if(state)state.weights=weights;
      const sizes=polygons().map(area);
      if(sizes.some(a=>!(a>0)) || Math.abs(sizes.reduce((a,b)=>a+b)-3)>1e-10)
        throw Error('lost pressure cell');
      // Keep equal absolute compliance. The original sensor uses unit rest.
      return sizes.map((a,i)=>1+(a-rest[i]));
    }
  };
}
