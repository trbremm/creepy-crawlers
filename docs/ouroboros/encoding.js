import {grow} from './learner.js'

// Preserve the cold start. Relabel states by observed futures, with no new queries.
export function recode({events,reps,table}) {
  const rows=new Map(events.at(-1).rows)
  const cold=rows.get('')
  const keys=reps.map(h=>[...rows.get(h)].map((v,i)=>Number(v!==cold[i])).join(''))
  const order=keys.map((_,i)=>i).sort((a,b)=>keys[a].localeCompare(keys[b]))
  const renamed=order.map(i=>table[i].map(([q,y])=>[order.indexOf(q),y]))
  return {order,keys,cells:grow(renamed)}
}
