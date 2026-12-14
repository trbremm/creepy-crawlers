import {grow, read} from '../docs/ouroboros/learner.js'

// Each table uses a,b,c,d as the class bits and e as x. No next class.
// Compilation alone sees the complete answers of the frozen child.
export function compile(rows) {
  function tree(column) {
    return grow(Array.from({length:16}, (_, q) =>
      [0,1].map(x => [0, rows[2*q+x][column]]))).y
  }
  return {buy:tree(0), door:[1,2,3,4].map(tree)}
}

const pins = ['~s0', '~s1', '~s2', '~s3', 'x']

// The only history interface is fetch(index). Reuse each fetched value for
// the rest of this turn, including across the reply boundary.
export function listen(gene, fetch, ask, pulse, pad, eager=false) {
  const cache = new Map(), env = {}
  let requests = 0
  function get(i) {
    if (!cache.has(i)) cache.set(i, fetch(i))
    return cache.get(i)
  }
  pins.forEach((pin,i) => {
    if (eager) get(i)
    Object.defineProperty(env,pin,{get() { requests++; return get(i) }})
  })
  const buy = read(gene.buy,env)
  const before = cache.size
  const reply = buy ? ask() : pad
  const door = read(gene.door[2*reply + pulse()],env)
  return {buy, door, before, requests}
}
