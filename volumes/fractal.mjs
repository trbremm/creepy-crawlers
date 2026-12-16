// Both time directions share the same fork. Only the root touches live tissue.
import {create as stem, predictor} from './extrapolator.mjs';

const mean=(a,b)=>a.map((x,i)=>(x+b[i])/2);
function rotate([x,y],degrees){
  const a=degrees*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
  return [c*x-s*y,s*x+c*y];
}

function branch(board,field,direction,node,point){
  const action=rotate(point.action,node.turn);
  let {acceleration,estimate}=point;
  for(let i=0;i<(node.span??board.fractal.span);i++){
    const next=field.predict(acceleration,estimate,action);
    // The live integrator uses the acceleration at the later endpoint.
    const later=direction>0?next:acceleration;
    estimate=estimate.map((x,j)=>x+direction*board.integration.dt*later[j]);
    acceleration=next;
  }
  return fold(board,field,direction,node,{acceleration,estimate,action});
}

function fold(board,field,direction,node,point){
  const children=node.children.map(child=>branch(board,field,direction,child,point));
  const signal=children.length?mean(point.acceleration,mean(...children.map(c=>c.signal))):point.acceleration;
  return {...point,signal,children,...(node.span?{span:node.span}:{})};
}

export function create(board,saved){
  const live=stem(board,saved?.live);
  const reverse=predictor(board,saved?.reverse);
  let previous=saved?.previous??null;
  let now=null;
  function sense(acceleration,returns,elapsed){
    if(now)throw Error('Missing motor copy');
    const pulse=returns?(board.overlap?returns:mean(returns.past,returns.future)):null;
    const decision=live.sense(acceleration,false,pulse,elapsed);
    now={acceleration,estimate:decision.estimate};
    return decision;
  }
  function commit(action,project,echo=null){
    if(!now)throw Error('Missing sensation');
    const {acceleration,estimate}=now;
    const forecast=live.commit(action);
    const back=previous?reverse.predict(acceleration,estimate,previous.action,true):null;
    let roots=null;
    if(project&&previous){
      const forward=predictor(board,live.save().field);
      roots=board.fractal.directions.map(d=>{
        const base=d<0?back:forecast;
        const a=board.echo&&echo?base.map((v,j)=>v-d*echo[j]):base;
        const later=d<0?acceleration:a;
        return fold(board,d<0?reverse:forward,d,board.fractal.root,{
          acceleration:a,action:d<0?previous.action:action,
          estimate:estimate.map((x,j)=>x+d*board.integration.dt*later[j])
        });
      });
    }
    // Learn the preceding sample only after this reconstruction is complete.
    if(previous)reverse.learn(previous.acceleration);
    previous={acceleration,action};
    now=null;
    return {forecast,back,roots};
  }
  function save(){
    if(now)throw Error('Save between ticks');
    return {live:live.save(),reverse:reverse.save(),previous};
  }
  return {sense,commit,save};
}
