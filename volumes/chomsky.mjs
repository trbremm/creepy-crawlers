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
    // Each frame carries a displaced state and a token address. Motors
    // choose changes, pushes and returns. There are no word IDs here.
    clauses(input,cut={}) {
      const frame=(state,at)=>({held:encode(state,cut),at});
      const stack=[frame(0,-1)], links=[], steps=[];
      const finish=ok=>({ok,links,steps});
      if(input.length>256) return finish(false);
      for(let pos=0;pos<input.length;pos++) {
        const f=stack.at(-1), token=input[pos];
        const action=decide(f.held,token,cut).action;
        steps.push([Math.round(f.held/gain)-1,token,action,stack.length-1]);
        if(action===0) return finish(false);
        if(action<=12) f.held=encode(action,cut);
        else if(action===13 || action===14) {
          if(stack.length>=32 || (cut.flat && stack.length>1)) return finish(false);
          stack.push(action===13 ? frame(5,pos) : frame(8,-1));
        } else if(action===15 || action===16) {
          if(stack.length<2) return finish(false);
          f.at=pos;
          f.held=encode(10,cut);
          const p=stack.at(-2);
          if(action===16 && p.at>=0) [p.at,f.at]=[f.at,p.at];
        } else {
          if(stack.length<2 || f.at<0) return finish(false);
          links.push([f.at,pos,action===17]);
          stack.pop();
          if(action===17) stack.at(-1).held=encode(13,cut);
          if(cut.overwrite && stack.length>1) stack.at(-1).at=f.at;
        }
      }
      return finish(stack.length===1 && Math.round(stack[0].held/gain)-1===13);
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
