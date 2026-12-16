import {replay} from '../docs/bolt/light-loop.js';
import {evidence} from '../docs/bolt/light-trust.js';

const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
for(let r=0;r<480;r++){
  const scene=['steady','pace','outage','detour','detour'][r%5];
  const {path}=replay({seed:62000+r,scene,drift:[0,6,12,12,18,24,30][r%7]},'learned');
  const rows=[];
  for(let i=101;i<path.length;i++){
    const f=path[i],id=f.nomination;
    if(!(id>=0))continue;
    const candidate=path[id],p=path[i-1];
    const {yaw,step}=f.reading;
    const dx=f.pos[0]-p.pos[0],dy=f.pos[1]-p.pos[1];
    const heading=yaw+p.bias;
    const turn=wrap(candidate.reading.yaw-heading);
    const x=p.fixed[0]+step*Math.cos(heading),y=p.fixed[1]+step*Math.sin(heading);
    const u=candidate.fixed[0]-x,v=candidate.fixed[1]-y;
    const dist=Math.hypot(u,v);
    const trail=end=>path.slice(end-11,end+1).map(t=>t.reading);
    rows.push([...evidence(trail(id),trail(i),dist,turn),
      dist,(u*(f.pos[0]-x)+v*(f.pos[1]-y))/(dist||1),
      turn,wrap(Math.atan2(dy,dx)-heading),
      Math.hypot(candidate.pos[0]-f.pos[0],candidate.pos[1]-f.pos[1])]);
  }
  console.log(JSON.stringify(rows));
}
