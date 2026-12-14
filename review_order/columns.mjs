import assert from 'node:assert/strict'
import {grow, read} from '../docs/ouroboros/learner.js'
import {run, sample, fitMenu} from '../ouroboros/energy_school.mjs'
import {receipts} from '../moving_jobs/trials.mjs'
import {scan} from '../receipt_witness/scan.mjs'

// Only the decision port is under review. No extension fit or held-out return.
const start = Number(process.argv[2])
assert([38, 86].includes(start))
const parent = run(1, false)
const {fn, cols} = parent.m
const gene = {fn, cols}
const threshold = Math.floor((parent.m.loss + parent.blind.loss) / 2)
assert.equal(threshold, 236967419)
const rows = []
for (let seed = start; seed < start + 12; seed++) {
  const data = sample(seed, false)
  for (const swap of [0, 1, 2, 3]) {
    const log = receipts(data.log, swap)
    const fit = fitMenu(log, [gene], fn.length + 2 * cols.length)
    // Local reproduction of spend_gate/replay.mjs's unexported spend().
    const selector = grow([[[0, 0], [0, 1]]]).y
    const gate = Number(read(selector, {x: Number(fit.loss > threshold)}))
    const witness = scan(log, gene, 32)
    rows.push({seed, swap, bits: [1, 0, gate, Number(witness.extend)],
      loss: fit.loss, fitCost: fit.cost, gateCost: 77,
      scanCost: witness.cost, seen: witness.seen})
  }
}
console.log(JSON.stringify({gene, threshold, rows}))
