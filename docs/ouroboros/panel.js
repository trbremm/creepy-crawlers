import {read} from './learner.js'
import {choose,vote,observe,gate,teacher} from './metabolism.js'
const rows=[0,1,2,3], jobs=[1,2,3]
// Prior panels arrive as four observations each. No access to the current panel.
export function predict(history,sensor,credit,mode,law={}){
  if(mode==='idle') return {outputs:[],costs:{},q:null,credit}
  const costs={}, bill=(key,n)=>{costs[key]=(costs[key]||0)+n;credit-=n}
  const cache=['cache','direct'].includes(mode), reflex=['zero','coin','idle'].includes(mode)
  const s={live:[],table:true,trees:{}}
  if(!reflex && !cache) for(const panel of history){
    let h=''
    for(const x of rows){
      h+=panel[x]
      bill('receive',law.wire??1)
      bill('write',1)
    }
    bill('dedup',4*s.live.length)
    if(!s.live.includes(h)) s.live.push(h)
  }
  const ask=law.ask??1200
  const wire=law.wire??1
  const outputs=[]
  let q=null, known=null
  const rent=law.rent??1
  bill('maintenance',4*s.live.length*rent)
  let split=s.live.length>1
  if((mode==='value' || mode==='learned') && s.live.length===2){
    let different=0
    for(const x of jobs){
      bill('estimate',3)
      different+=+(s.live[0][x]!==s.live[1][x])
    }
    if(mode==='learned'){
      bill('decide',1)
      split=read(law.tree,{a:+(different===3),b:+!law.immediate})
    } else split=500*(law.immediate?Math.min(1,different):different)>ask
  }
  const room=credit>=ask+wire+10*s.live.length+5
  const gateIn=+(cache || split)
  bill('authorize',1)
  const allow=mode==='teacher'?teacher(gateIn,+room):read(gate.tree,{a:gateIn,b:+room})
  if(allow && !['passive','cut'].includes(mode)){
    q=cache?+(mode==='direct'):mode==='fixed'?0:mode==='random'?law.random:choose(s,bill)
    if(q!==null){
      bill('purchase',ask+wire)
      const y=sensor(q)
      if(cache){known=y;bill('write',1)}
      else if(mode!=='discard') observe(s,q,mode==='shuffle'?law.fake:y,bill)
    }
  }
  const held=[]
  for(const x of jobs){
    if(cache) bill('lookup',1)
    const g=cache && q===x ? known : mode==='coin'?+law.coin[x]:+(vote(s,x,bill)>s.live.length/2)
    if(mode!=='idle') outputs.push(g)
    bill('maintenance',s.live.length*4*rent)
    if(law.immediate) observe(s,x,sensor(x),bill)
    else held.push(x)
  }
  // Corrections have the same delivery charge on either clock.
  for(const x of held) observe(s,x,sensor(x),bill)
  bill('feedback',3*wire)
  return {outputs,costs,q,credit}
}
