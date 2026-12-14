import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import * as stock from '../docs/ouroboros/learner.js'

// Change the offer in memory. Guard against silently drifting from the actual learner.
const source = readFileSync(new URL('../docs/ouroboros/learner.js', import.meta.url), 'utf8')
const declaration = "const suffixes=['0','1']"
assert.equal(source.split(declaration).length, 2)
const reduced = await Promise.all(['0','1'].map(bit => {
  const js = source.replace(declaration, "const suffixes=['" + bit + "']")
  return import('data:text/javascript;base64,' + Buffer.from(js).toString('base64'))
}))
const part = stock.mirror(stock.original)

function reset(id, stateSwap, actionSwap) {
  // Relabel both the cold state and every transition destination.
  const table = [0,1].map(q => [0,1].map(x => {
    const m = id >> (4*(q ^ stateSwap) + 2*(x ^ actionSwap))
    return [((m >> 1)&1) ^ stateSwap, m&1]
  }))
  return word => {
    let q = stateSwap, output = ''
    for (const x of word) {
      const [next, y] = table[q][x]
      output += y
      q = next
    }
    return output
  }
}

function trial(id, s, a, drop, arms) {
  const ask = reset(id,s,a)
  const learner = drop ? reduced[1 ^ a] : stock
  const results = arms.map(arm => learner.discover(ask,arm,2,part))
  if (results.length === 2) assert.deepEqual(results[0],results[1])
  const {table, genome, probes, reps} = results[0]
  return {table, cells:genome.cells, probes, reps}
}

const [id,s,a] = process.argv.slice(2).map(Number)
const pair = ['raw','child']
console.log(JSON.stringify({
  cut:trial(id,s,a,false,['cut']),
  withheld:trial(id,s,a,true,pair),
  restored:trial(id,s,a,false,pair)
}))
