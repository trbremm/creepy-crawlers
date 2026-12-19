// Passive dye on a fixed open grid, independent of visual sensing.
// Conservative upwind advection, diffusion and loss per 20 ms.
const n=64,h=.2;
export const blank=()=>Array(n*n).fill(0);
function stencil([u,v],fn){
  const x=u/h+n/2,y=v/h+n/2,i=Math.floor(x),j=Math.floor(y);
  if(i<0||j<0||i>=n-1||j>=n-1)return;
  for(let a=0;a<2;a++)for(let b=0;b<2;b++)
    fn((j+b)*n+i+a,(a?x-i:1-x+i)*(b?y-j:1-y+j));
}
export function tide(old,flow,sources){
  const p=blank(),[x,y]=flow.map(v=>v*.02/h);
  const a=.042+Math.max(0,x),b=.042+Math.max(0,-x);
  const c=.042+Math.max(0,y),d=.042+Math.max(0,-y);
  const keep=.991-a-b-c-d;
  if(keep<0)throw Error('Unstable tide');
  for(let j=1;j<n-1;j++)for(let i=1;i<n-1;i++){
    const k=j*n+i;
    p[k]=keep*old[k]+a*old[k-1]+b*old[k+1]+c*old[k-n]+d*old[k+n];
  }
  for(const point of sources)stencil(point,(k,w)=>p[k]+=.16*w);
  return p;
}
export function scent(p,point){
  let x=0;
  stencil(point,(k,w)=>x+=p[k]*w);
  return x/(.035+x);
}
export function samplePlume(sea,world,s){
  const p=world.plume;
  const [x,y]=sea.center;
  s.nose=sea.arms.map((arm,i)=>{
    const a=sea.d.qpos[2]+i*Math.PI/4-7*Math.PI/8;
    return scent(p,[x+.32*Math.cos(a),y+.32*Math.sin(a)]);
  });
  s.chemical=sea.arms.map(arm=>arm.slice(1).map(point=>scent(p,point)));
  world.plume=tide(p,world.current,world.noSource?[]:(world.sources?.(sea)??sea.food.slice(0,2)));
}
