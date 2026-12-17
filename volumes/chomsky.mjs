// Pushdown organ. A stack frame holds the raw middle-sheet displacement
// caused by the grammar instrument's destination pulse. No action table.
import {tissue} from './voice.mjs';

export function develop(board,saved) {
  const {gene:g,tissue:mesh,receptors,sites,motors}=board;
  const sensory=tissue({...mesh,substeps:g.clock});
  const motor=tissue({...mesh,substeps:g.output_ticks});
  const drive=motors.map(i=>100+i), outputs=motors.map(i=>150+i);
  const gain=mesh.damping*mesh.axial**4;
  const memory=saved ? structuredClone(saved) : {seed:g.seed,lessons:0,weights:[]};
  let rng=g.seed;
  if (!saved) memory.weights=Array.from({length:g.capacity*g.alphabet},()=>motors.map(()=>{
    rng=(Math.imul(rng,1664525)+1013904223)>>>0;
    return g.initial*(2*rng/4294967296-1);
  }));
  if (memory.seed!==g.seed || !Number.isSafeInteger(memory.lessons) || memory.lessons<0 ||
      memory.weights.length!==g.capacity*g.alphabet || !memory.weights.every(row=>
        row.length===motors.length && row.every(w=>Number.isFinite(w)&&Math.abs(w)<3)))
    throw Error('bad checkpoint');

  function encode(state,cut) {
    return sensory.pulse(receptors,[state+1,0],sites,cut)[0];
  }
  function decide(held,token,cut={}) {
    const heard=sensory.pulse(receptors,[0,token+1],sites,cut)[1];
    const x=(cut.erase?0:held)/gain-1, y=heard/gain-1;
    const contacts=[], packet=motors.map(()=>0);
    // Overlapping place fields. Only local receptors within four widths fire.
    const radius=4*g.width;
    let total=0;
    for (let i=Math.max(0,Math.ceil(x-radius)); i<=Math.min(g.capacity-1,x+radius); i++)
      for (let j=Math.max(0,Math.ceil(y-radius)); j<=Math.min(g.alphabet-1,y+radius); j++) {
        const f=Math.exp(-((i-x)**2+(j-y)**2)/(2*g.width**2));
        contacts.push([i*g.alphabet+j,f]); total+=f;
      }
    for (const [index,f] of contacts)
      memory.weights[index].forEach((w,k)=>{packet[k]+=w*f/total;});
    const loads=motor.pulse(drive,cut.muteMotor ? packet.map(()=>0) : packet,outputs).map(v=>v/(mesh.damping*mesh.axial**2));
    const action=motors.reduce((a,b)=>loads[a]>=loads[b]?a:b);
    return {action,loads,contacts,total,held,heard};
  }
  return {
    // Three pen banks. A nonzero pulse latches its bank for this scene.
    illustrate(cells,cut={}) {
      const plan=[0,0,0];
      for (const [state,token] of cells) {
        const bank=token%3;
        if (!plan[bank]) plan[bank]=decide(encode(state,cut),token,cut).action;
      }
      return plan;
    },
    probe(state,token,cut={}) {
      return decide(encode(state,cut),token,cut);
    },
    respond(state,token) {
      return decide(encode(state,{}),token).action;
    },
    practice(state,token,judge,freeze) {
      const d=decide(encode(state,{}),token);
      const reward=judge(d.action);
      if (!freeze) for (const [index,f] of d.contacts)
        memory.weights[index][d.action]+=g.rate*f/d.total*(reward-d.loads[d.action]);
      memory.lessons++;
      return d.action;
    },
    parse(input,tool,cut={}) {
      const stack=[{held:encode(0,cut)}], steps=[];
      let pos=0, peak=1;
      const fail=reason=>({ok:false,at:pos,reason,steps,peak});
      for (let n=0;n<24*(input.length+1);n++) {
        const token=pos<input.length?input[pos]:tool.end;
        const frame=stack.at(-1);
        const {action}=decide(frame.held,token,cut);
        const state=Math.round(frame.held/gain)-1;
        steps.push([state,token,action]);
        if (action===0) return fail('reject');
        if (action===2) {
          if (pos!==input.length || stack.length!==2) return fail('premature acceptance');
          return {ok:true,tree:frame.node,steps,peak};
        }
        let symbol,node;
        if (action===1) {
          if (pos===input.length) return fail('shift past end');
          symbol=token; node=pos++;
        } else {
          const rule=tool.rules[action-3];
          if (!rule || rule[1]>=stack.length) return fail('bad reduction');
          symbol=rule[0];
          const args=stack.splice(stack.length-rule[1]);
          node=[action-2,...args.map(a=>a.node)];
        }
        const origin=Math.round(stack.at(-1).held/gain)-1;
        const to=tool.edges[origin]?.[symbol];
        if (to===undefined) return fail('missing transition');
        stack.push({held:encode(to,cut),node});
        peak=Math.max(peak,stack.length);
      }
      return fail('step limit');
    },
    save:()=>structuredClone(memory)
  };
}
