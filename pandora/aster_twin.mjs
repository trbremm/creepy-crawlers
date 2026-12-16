// Outside the brain. The only feedback is the packet, never the pose or score.
import {createTwin} from '../docs/sphero/twin.mjs';

export function trial(grow,board,seed,cut,steps){
  const phase=seed*2.39996323;
  const parameters={width:.30,height:.23,motorTau:.14+.035*(seed%5),
    rollingDrag:.15+.1*(seed%4),restitution:.15+.1*(seed%6),observeEvery:20};
  const start=[.15+.09*Math.cos(phase),.115+.063*Math.sin(phase)];
  const world=createTwin({parameters,start,seed});
  const brain=grow(board);
  let sample=world.observe(), roll=[0,0], powered=0, stalled=0, longest=0, spell=0;
  let error=0,baseline=0,scored=0,travel=0,first;
  const cells=new Set(),path=[];
  for(let i=0;i<steps;i++){
    const {velocity,t,acceleration}=sample;
    const packet={t,velocity,light:35,ports:{velocity,acceleration,
      speed:[Math.hypot(...velocity)],applied_roll:roll}};
    const intent=brain.sense(packet,cut);
    if(!i)first=[intent.speed,intent.heading];
    if(intent.aster?.error!=null){
      error+=intent.aster.error;
      baseline+=intent.aster.baseline;
      scored++;
    }
    const speed=Math.min(20,Math.round(intent.speed*936))/936;
    const heading=Math.round(intent.heading*180/Math.PI)*Math.PI/180;
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    const prior=sample.position;
    sample=world.interval({speed,heading},{},20);
    const [x,y]=sample.position;
    const dist=Math.hypot(x-prior[0],y-prior[1]);
    travel+=dist;
    if(speed>0)powered++;
    if(speed>0&&dist<.001){stalled++;longest=Math.max(longest,++spell);}
    else spell=0;
    cells.add(Math.floor(x/.04)+','+Math.floor(y/.04));
    if(i%5===0)path.push([x,y].map(v=>Math.round(v*1000)));
  }
  return {seed,first,cells:cells.size,powered:powered/10,stalled:stalled/10,
    longest:longest/10,travel,forecast:scored?Math.sqrt(error/scored):null,
    baseline:scored?Math.sqrt(baseline/scored):null,path};
}
