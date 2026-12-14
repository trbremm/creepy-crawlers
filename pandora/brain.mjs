/** One execution for both the motor request and the displayed internal state. */
export function createBrain(board, engine) {
  const {payload,sha256} = board;
  const {settings,body} = payload.robot;
  const {program} = payload.cases[0];
  if (board.format!=='drfrankenstein-volume' || board.version!==1 || payload.kind!=='scalar' ||
      body!=='bolt_direct' || !['patrol','reach','return'].includes(settings.goal) ||
      Object.keys(program.inputs).join()!=='x_m' || Object.keys(program.outputs).join()!=='left,right')
    throw Error('Expected a Pandora direct board');
  engine.verify({version:1,runs:payload.cases});
  const prepared=engine.prepare(program,[]);
  const cells=program.names.filter(n=>/^root\/beat\/ring\/c\d+$/.test(n));
  const slots=['root/beat/tick','root/heading/reverse','root/edge/high'];
  if(settings.goal==='return') slots.push('root/crossed/reverse');
  if(settings.goal!=='reach') slots.push('root/edge/low');
  if(cells.length*2!==settings.period) throw Error('Clock size differs');
  for(const name of [...slots,...cells]){
    const i=program.names.indexOf(name);
    if(i<0) throw Error('Missing observation '+name);
    prepared.outputs.push(i);
  }
  const step=engine.createStepper(prepared);
  let next=0;
  function controller(sample,frame){
    const x=sample?.position?.[0];
    if(!Number.isFinite(x)||frame!==next) throw Error('Expected consecutive locator frames');
    const [left,right,tick,memory,high,...values]=step([[program.inputs.x_m[0],x]]);
    if(!Number.isFinite(left)||!Number.isFinite(right)) throw Error('Invalid motor output');
    const done=settings.goal==='reach'?memory:settings.goal==='return'?values.shift():false;
    const low=settings.goal==='reach'?false:values.shift();
    next++;
    return {left,right,mind:{sha256,settings,tick,high,low,done,
      reverse:settings.goal!=='reach' && memory,cells:values}};
  }
  controller.traceMind=true;
  return controller;
}
