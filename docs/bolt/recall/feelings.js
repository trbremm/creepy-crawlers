// Learn the cost of the end we actually used. No teacher or shadow trip.
// Neighbourhoods rotate with the ball. Keep left and right distinct.
function context(pose,goal){
  const [x,y]=goal.map((v,i)=>v-pose.pos[i]);
  const bearing=Math.atan2(y,x)-pose.th;
  const sector=(Math.round(bearing*60/Math.PI)+120)%120;
  const speed=pose.velocity[0]*Math.cos(pose.th)+pose.velocity[1]*Math.sin(pose.th);
  return [sector,Math.round(Math.hypot(x,y)*20),Math.round(speed*6)].join('/');
}

export class Feelings {
  constructor(){
    this.cells=new Map();
    this.count=0;
  }
  choose(pose,goal,prior,body,learn){
    const key=context(pose,goal);
    const pair=this.cells.get(key);
    let reverse=prior;
    this.reason='School';
    if(pair?.every(Boolean)){
      const difference=pair[0].cost-pair[1].cost;
      if(Math.abs(difference)>.1){reverse=difference>0;this.reason='Remembered';}
      if(learn&&(pair[0].n+pair[1].n)%8===0){reverse=!reverse;this.reason='Rechecking';}
    }else if(learn&&pair){
      reverse=Boolean(pair[0]);
      this.reason='Trying the other end';
    }
    if(learn)body.lesson={key,reverse,time:body.time,drive:body.energy.driveJoules,hits:body.hits};
    return reverse;
  }
  settle(body,arrived){
    const t=body.lesson;
    if(!t)return;
    body.lesson=null;
    const seconds=body.time-t.time+body.ports.dt;
    const drive=body.energy.driveJoules-t.drive;
    const hits=body.hits-t.hits;
    const cost=seconds+.4*drive+4*hits+(arrived?0:12);
    const pair=this.cells.get(t.key)??[null,null];
    const i=Number(t.reverse),old=pair[i];
    pair[i]={cost:old?old.cost+.4*(cost-old.cost):cost,n:(old?.n??0)+1};
    this.cells.set(t.key,pair);
    this.last={seconds,drive,hits,arrived,cost,reverse:t.reverse};
    this.count++;
  }
}
