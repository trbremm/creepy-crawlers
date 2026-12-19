import {sketch} from '../volumes/sketch.mjs';
import {develop} from '../volumes/escher.mjs';

export function mark(paper,w,action){
  const {i,dx,dy,pressure}=action;
  for(let j=0;j<5;j++){
    const p=i+j*(dx+w*dy);
    if(p<0||p>=paper.length||p%w!==i%w+j*dx)throw Error("illegal mark");
    paper[p]=Math.min(1,paper[p]+pressure);
  }
}

// Only this 25-value optical reduction reaches a reader.
export function camera(paper){
  const pic=Array(25).fill(0),count=pic.slice();
  paper.forEach((v,i)=>{
    const j=Math.floor((i%24)*5/24)+5*Math.floor(Math.floor(i/24)*5/18);
    pic[j]+=v;count[j]++;
  });
  return pic.map((x,j)=>x/count[j]);
}

export function draw(pen,goal,reader,second,limit,cut={},k=0){
  const paper=Array(432).fill(0),log=[];
  for(let t=0;t<=limit;t++){
    const pixels=camera(paper);
    const vote=reader.look(pixels).action,other=second.look(pixels).action;
    const move=t===limit?null:pen.move(goal,paper,cut,k);
    log.push({vote,other,move,loss:goal.reduce((s,v,j)=>s+(v-paper[j])**2,0)});
    if(!move)break;
    mark(paper,24,move);
  }
  return {log,paper};
}

export function run({board,goals,eyes,saved,practice=false,price=.015}){
  const readers=eyes.map(({organ,state})=>develop(organ,state));
  const pen=sketch(board,saved);
  const target=goals[1];
  if(board.gene.gains)return space(board.gene,pen,goals,readers,practice,price);
  if(practice){
    const stages=[];
    for(let i=0;i<=128;i++){
      if([0,2,6,16,128].includes(i))stages.push({i,...draw(pen,target,...readers,board.gene.horizon)});
      if(i===128)break;
      const arm=pen.babble(),pad=Array(81).fill(0);
      mark(pad,9,{i:40,...arm});
      pen.observe(arm.a,pad);
    }
    const log=stages.at(-1).log;
    for(let t=0;t<=board.gene.horizon;t++){
      const n=Math.min(log.length-1,t);
      pen.reinforce(t,Number(log[n].vote===1)-price*t);
    }
    return {stages,state:pen.save()};
  }
  const plan=pen.plan({});
  const exam={};
  for(const key of ["live","dry","split","muteMotor","blind"])
    exam[key]=draw(pen,target,...readers,plan,{[key]:true});
  const all=goals.map(goal=>draw(pen,goal,...readers,plan));
  return {plan,exam,all};
}

function without(log,t,skip){
  const paper=Array(432).fill(0);
  for(let i=0;i<t;i++)if(i!==skip)mark(paper,24,log[i].move);
  return camera(paper);
}

function space(g,pen,goals,eyes,practice,price){
  const [a,b]=eyes;
  if(practice){
    for(let i=0;i<128;i++){
      const arm=pen.babble(),pad=Array(81).fill(0);
      mark(pad,9,{i:40,...arm});
      pen.observe(arm.a,pad);
    }
    const accepted=p=>eyes.every(eye=>eye.look(p).action===1);
    const trials=g.gains.map((_,k)=>{
      const {log}=draw(pen,goals[1],a,b,g.horizon,{},k);
      let first=null,robust=null;
      for(let t=0;t<=g.horizon;t++){
        let ok=t<log.length && accepted(without(log,t,-1));
        if(ok && first===null)first=t;
        for(let j=0;ok&&j<t;j++)ok=accepted(without(log,t,j));
        if(ok && robust===null)robust=t;
        pen.reinforce(t,Number(ok)-price*t,k);
      }
      return {first,robust,log};
    });
    return {trials,state:pen.save()};
  }
  const {limit,k}=pen.intention();
  const exam={};
  for(const key of ["live","dry","split","muteMotor","blind"])
    exam[key]=draw(pen,goals[1],a,b,limit,{[key]:true},k);
  const all=goals.map(goal=>draw(pen,goal,a,b,limit,{},k));
  const drops=exam.live.log.slice(1).map((_,j)=>eyes.map(eye=>
    eye.look(without(exam.live.log,limit,j)).action));
  const votes=all.map(view=>eyes.map(eye=>eye.look(camera(view.paper)).action));
  return {limit,k,exam,all,drops,votes};
}
