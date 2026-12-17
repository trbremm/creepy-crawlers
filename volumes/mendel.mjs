// Three sets of plastic contacts reuse the same volume geometry and clock.
// Only a paid response can carry specimen information into the pupil.
import {develop as organ} from './cajal_stop.mjs';

export function develop(board,saved) {
  const banks=board.banks.map((b,i)=>organ(b,saved?.[i]));
  const [inspect,edit,forecast]=banks;
  return {
    trial(bits,variable,target,consult,teach,price,cut) {
      const cues=[...bits,Number(variable)];
      inspect.inspect([0,...cues],cut);
      const reports=[1,2,3,4,5,6,7,8];
      const first=inspect.choose(cut.alone ? reports : [0,...reports],teach);
      const unaided=reports.reduce((a,b)=>first.loads[a]>=first.loads[b]?a:b)-1;
      const ask=first.action===0;
      let reply=0, prediction=first.action-1;
      if (ask) {
        reply=1+consult();
        inspect.sense(reply-1,price,cut);
        prediction=inspect.choose(reports,teach).action-1;
      }
      edit.inspect([reply,...cues,target],cut);
      const change=edit.choose([0,1,2],teach);
      forecast.inspect([reply,...cues,change.action],cut);
      const after=forecast.choose([0,1,2,3,4,5,6,7],teach);
      return {unaided,ask,prediction,flip:change.action,expected:after.action,
              trace:[first,change,after]};
    },
    finish(rewards,teach) {
      banks.forEach((b,i)=>b.finish(rewards[i],teach));
    },
    save:()=>banks.map(b=>b.save())
  };
}


// Optional second school. The established pupil supplies the initial proposal.
// New sensory inputs are changes in the three reported contact bits.
export function experimenter(board,saved) {
  const banks=board.extra.map((b,i)=>organ(b,saved?.[i]));
  const [plan,edit,forecast]=banks;
  let tested=false;
  return {
    revise(p,bits,variable,target,experiment,teach,cut) {
      plan.inspect([...bits,Number(variable),target],cut);
      const action=plan.choose(cut.skip ? [0] : cut.must ? [1,2,3] : [0,1,2,3],teach);
      p.trace.push(action);
      tested=action.action!==0;
      if (!tested) return;
      const test=action.action-1;
      const observed=experiment(test);
      const difference=[0,1,2].map(j=>((observed>>j)&1)-((p.prediction>>j)&1));
      const lesion={split:cut.split || cut.block};
      edit.inspect([...difference,test,target],lesion);
      const change=edit.choose([0,1,2],teach);
      forecast.inspect([...difference,test,change.action],lesion);
      const effect=forecast.choose([0,1,2],teach);
      p.trace.push(change,effect);
      p.flip=change.action;
      // Each forecast lane names one branch relative to the prior anatomy.
      p.expected=p.prediction^(1<<effect.action);
    },
    finish(rewards,teach,fee) {
      plan.finish(rewards[1]-(tested ? fee : 0),teach);
      if (tested) {
        edit.finish(rewards[1],teach);
        forecast.finish(rewards[2],teach);
      }
    },
    save:()=>banks.map(b=>b.save())
  };
}
