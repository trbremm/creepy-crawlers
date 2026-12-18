import {round as school} from './dreamscape_school.mjs';
import assert from 'node:assert/strict';
import {isDeepStrictEqual as same} from 'node:util';

export function round(grow,{boards, seed, gripOffset, offset}){
  const nursery=school(grow,{boards,seed,mask:0,offset:[0,0]}).state;
  const test=prior=>school(grow,{boards,seed,mask:7,offset,corner:true,prior}).row;
  function fork(options={},tape=null){
    const inputs=[],rings=[];
    let awake;
    function observe(...args){
      const brain=grow(...args);
      return {...brain,sense(p){
        const index=inputs.length;
        inputs.push(structuredClone(p));
        const intent=brain.sense(tape?structuredClone(tape[index]):p);
        rings.push(intent.memory.slice());
        if(inputs.length===180)awake=brain.save();
        return intent;
      }};
    }
    const {row,state}=school(observe,{boards,seed,prior:structuredClone(nursery),
      mask:7,offset:[0,0],...options});
    assert.equal(inputs.length,180);
    return {inputs,rings,awake,state,row};
  }
  const a=fork(),b=fork({gripOffset}),cut=fork({gripOffset},a.inputs);
  const uniform=fork({mask:5}),passive=fork({gripOffset,passive:true});
  const first=(x,y)=>x.findIndex((v,i)=>!same(v,y[i]));
  const ports=Object.fromEntries(Object.keys(a.inputs[0].ports).map(k=>
    [k,first(a.inputs.map(p=>p.ports[k]),b.inputs.map(p=>p.ports[k]))]));
  const fields=(x,y)=>Object.keys(x).filter(k=>!same(x[k],y[k]));
  const changed=fields(a.state.memory,b.state.memory);
  const before=x=>test({...x.state,memory:x.awake});
  const swapped=test({...b.state,memory:{...b.state.memory,trail:a.state.memory.trail}});
  const original=test(a.state),shifted=test(b.state);
  const cutMatched=same(a.state.memory,cut.state.memory)&&cut.row.hash===a.row.hash
    &&same(test(cut.state),original);
  return {states:[a.state,b.state],row:{seed,originalSlip:a.row.slip,shiftedSlip:b.row.slip,
    sensorChanged:first(a.inputs,b.inputs)>=0,firstPortTick:ports,
    firstRingTick:first(a.rings,b.rings),awakeChanges:fields(a.awake,b.awake),
    memoryChanged:changed.length>0,asleepChanges:changed,
    movementChanged:original.hash!==shifted.hash,cutMatched,
    practice:{original:a.row,shifted:b.row,cut:cut.row,uniform:uniform.row,passive:passive.row},
    corner:{original,shifted,swapped,awakeOriginal:before(a),awakeShifted:before(b)}}};
}
