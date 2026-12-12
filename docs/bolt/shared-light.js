// Registered samples around a circuit, indexed by path position.
// A visit approximates a tour short enough for the lighting to hold.
function random(seed){
  let x=seed>>>0;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)+.5)/4294967296;
}
const list=(n,f)=>Array.from({length:n},(_,i)=>f(i));
export const spots=list(8,i=>[2.5+1.75*Math.cos(i*Math.PI/4),2+1.3*Math.sin(i*Math.PI/4)]);
const lamp=([x,y,p],[u,v])=>p/(1+((x-u)**2+(y-v)**2)/2.15**2)**1.5;

export function visit(seed,t,scene='shared',level){
  const layout=random(Math.imul(seed,7919)),rand=random(Math.imul(seed,31337)+Math.imul(t,91009));
  const draw=rand();
  const common=level??(.5-.5*Math.cos(Math.PI*draw));
  const intensity=scene==='local'||scene==='electric'?0:common;
  const rooms=list(9,r=>{
    const power=.6+.8*layout(),reverse=layout()<.5;
    const lamps=list(4,()=>[.4+4.2*layout(),.4+3.2*layout(),180+210*layout()]);
    const windowGain=.65+.7*layout();
    const own=.5-.5*Math.cos(Math.PI*rand());
    const sky=scene==='independent'?own:intensity;
    const change=rand(),which=Math.floor(rand()*3);
    const switched=scene==='local'?(r===2?1:0):scene==='electric'?0:
      change<.18?1:change<.36?-1:0;
    const first=[],now=[],profile=[];
    for(const point of spots){
      const lux=45+power*lamps.slice(0,3).reduce((sum,l)=>sum+lamp(l,point),0);
      const distance=scene==='rotated'?point[1]*1.25:reverse?5-point[0]:point[0];
      const daylight=sky*windowGain*(80+420*Math.exp(-distance/2));
      profile.push(daylight);
      const extra=['clean','even','reverse'].includes(scene)?0:switched*power*lamp(lamps[switched===1?3:which],point);
      const electric=scene==='electric'?common*200:0;
      first.push(lux+10*(layout()-.5));
      now.push(lux+daylight+extra+electric+10*(rand()-.5));
    }
    if(scene==='even'||scene==='reverse'){
      const avg=profile.reduce((a,b)=>a+b)/profile.length;
      for(let j=0;j<8;j++)now[j]+=(scene==='even'?avg:profile[7-j])-profile[j];
    }
    return {first,now,sky};
  });
  return {rooms:rooms.map(({first,now})=>({first,now})),intensity:rooms[8].sky};
}

export const difference=room=>room.now.map((v,j)=>v-room.first[j]);

// Each level partitions 64 observations exactly once. Only membership changes.
export function partitions(kind){
  const rand=random(719);
  return [1,2,4,8].map(size=>{
    const indices=list(64,i=>kind==='overlap'&&size>=4?(i%8)*8+Math.floor(i/8):i);
    if(kind==='flat'&&size>1){
      for(let j=63;j>0;j--){
        const k=Math.floor(rand()*(j+1));
        [indices[j],indices[k]]=[indices[k],indices[j]];
      }
    }
    return list(64/size,g=>indices.slice(g*size,(g+1)*size));
  });
}
