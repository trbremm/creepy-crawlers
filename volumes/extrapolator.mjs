// A local prediction field on the founder geometry. No simulator or goal access.
import {tissueFactory,exchangeField} from './lobes.mjs';
import {create as lobes} from './inertial_lobes.mjs';

const zero=[0,0];
const scale=(v,s)=>v.map(x=>x*s);
export function predictor(board,saved){
  const {volume,rate,acceleration_scale:A}=board;
  const {bonds,geometry,body:{drive:D}}=volume;
  const n=geometry.xyz.length;
  const degree=new Uint16Array(n);
  for(const [i,j] of bonds){degree[i]++;degree[j]++;}
  const gain=volume.material.diffusion/Math.max(...degree);
  const axis=geometry.xyz.map(([x,y])=>{
    const d=Math.hypot(x,y)||1;
    return [x/d,y/d];
  });
  // Each site has three plastic contacts on a signed spatial basis.
  const weights=saved?structuredClone(saved.weights):axis.map(()=>[0,0,0]);
  let pending=saved?.pending??null;
  function predict(sense,velocity,action,remember=false){
    const inputs=[scale(sense,1/A),scale(velocity,1/D),scale(action,1/D)];
    const channels=inputs.map(([x,y])=>{
      const local=axis.map(([a,b])=>Math.tanh(a*x+b*y));
      const change=new Float64Array(n);
      exchangeField(bonds,gain,local,change);
      return local.map((s,i)=>s+.1*change[i]);
    });
    const output=[0,0];
    for(let i=0;i<n;i++){
      const activity=weights[i].reduce((sum,w,k)=>sum+w*channels[k][i],0);
      for(let j=0;j<2;j++)output[j]+=axis[i][j]*activity*2*A/n;
    }
    if(remember)pending={channels,output};
    return output;
  }
  function learn(actual){
    if(!pending)return;
    const {channels,output}=pending;
    const error=actual.map((x,j)=>(x-output[j])/A);
    for(let i=0;i<n;i++){
      const local=axis[i][0]*error[0]+axis[i][1]*error[1];
      const norm=.25+channels.reduce((s,c)=>s+c[i]**2,0);
      for(let k=0;k<3;k++)weights[i][k]+=rate*local*channels[k][i]/norm;
    }
    pending=null;
  }
  return {learn,predict,save:()=>structuredClone({weights,pending})};
}

export function create(board,saved,virtual=false){
  const pair=lobes(board,board.ports,saved?.pair);
  const stem=tissueFactory(board.volume)(saved?.stem);
  const field=predictor(board,saved?.field);
  const drive=board.volume.body.drive;
  let previous=saved?.previous??zero;
  let current=null;
  function sense(acceleration,cut=false,treeReturn=null,elapsed){
    if(current)throw Error('Missing motor copy');
    if(!virtual)field.learn(acceleration);
    const {intent,estimate}=pair.step(acceleration,elapsed);
    const feedback=cut?[0,0]:scale(previous,board.feedback/board.acceleration_scale);
    let modes;
    if(!cut&&board.stem_modes&&treeReturn?.spectra){
      modes={...treeReturn,orders:board.overlap.orders,scale:board.overlap.scale,
        gain:board.feedback/board.acceleration_scale};
      if(board.echo)modes.loads=[];
    }else if(treeReturn&&!cut)for(let j=0;j<2;j++)feedback[j]+=treeReturn[j]*board.feedback/board.acceleration_scale;
    const request=scale(stem.sample(scale(intent,1/drive),feedback,modes),drive);
    current={acceleration,estimate};
    if(modes?.loads){
      const faces=[0,1].map(j=>['x','y'].map(axis=>
        2*modes.loads.reduce((v,r)=>v+r[axis]*r.pair[j],0)/modes.loads.length));
      return {request,proposal:intent,estimate,feedback,faces};
    }
    return {request,proposal:intent,estimate,feedback};
  }
  function imagine(action){
    if(!current)throw Error('Sense before imagining');
    return field.predict(current.acceleration,current.estimate,action);
  }
  function commit(delivered){
    if(!current)throw Error('Missing sensation');
    previous=field.predict(current.acceleration,current.estimate,delivered,!virtual);
    current=null;
    return previous;
  }
  function snapshot(){
    return {pair:pair.save(),stem:stem.save(),field:field.save(),previous};
  }
  function save(){
    if(current)throw Error('Save at a tick boundary');
    return snapshot();
  }
  function rollout(first,hold=false,elapsed){
    if(!current||virtual||!board.rollout)throw Error('Expected a live sensory frame');
    const forecast=imagine(first);
    const copy=snapshot();
    copy.previous=forecast;
    const shadow=create(board,copy,true);
    const future=[{action:[...first],forecast}];
    for(let i=1;i<board.rollout.steps;i++){
      const {estimate,request}=shadow.sense(future[i-1].forecast,false,null,elapsed);
      const action=hold?[...first]:request;
      future.push({action,estimate,forecast:shadow.commit(action)});
    }
    return future;
  }
  return {sense,imagine,commit,save,rollout};
}

