import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {grow, read} from '../docs/ouroboros/learner.js'
import {family} from '../ouroboros/lazy_energy.mjs'
import {run, sample, fitMenu, flat, candidates, decide, settle} from '../ouroboros/energy_school.mjs'

// Environment only. Preserve the order of the physical panels.
function view(pair, swap) {
  return pair.map(row => {
    const bits = [...row]
    ;[bits[0], bits[swap]] = [bits[swap], bits[0]]
    return bits.join('')
  })
}

function score(test, swap, model) {
  const blocks = [200, 1200].map(price => {
    let buys = 0, credit = 0
    for (const pair of test) for (const truth of pair) {
      const {mode, cost} = decide(view(pair, swap), model, price)
      buys += Number(mode === 'active')
      credit += settle(pair, truth, false, price, mode) - cost
    }
    return {buys, credit}
  })
  return {buys: blocks.map(b => b.buys), held: 100 * (blocks[0].credit + blocks[1].credit)}
}

function receipts(log, swap) {
  return log.map(({p, arm, net}) => ({p: view(p, swap), arm, net}))
}

function firstReserve() {
  for (const row of family(false)) if (row.balance >= row.cost) return row
  throw Error('unfunded')
}
const {balance, gene, seed: fundingSeed} = firstReserve()
assert.equal(fundingSeed, 21)
assert.equal(balance, 2474986)
const copy = gene.fn.length + gene.cols.length * 2
const triples = candidates(gene.fn).filter(m => m.cols.length === gene.cols.length)
const others = triples.filter(m => m.cols.join() !== gene.cols.join())
assert.equal(others.length, 3)

// Run the negative control before measuring or applying the spend rule.
const control = sample(25, false)
const stale = fitMenu(receipts(control.log, 1), [gene], copy)
const price = fitMenu(receipts(control.log, 1), [flat])
const loss = score(control.test, 1, stale).held - score(control.test, 1, price).held - stale.cost + price.cost
assert.equal(loss, -186134)

const parent = run(1, false)
assert.deepEqual({fn: parent.m.fn, cols: parent.m.cols}, gene)
const rule = {threshold: Math.floor((parent.m.loss + parent.blind.loss) / 2), outputs: [0, 1]}
assert(Number.isSafeInteger(rule.threshold))
const charges = {produce: 5, copy: 64 + 2, compile: 2, read: 4}
const overhead = Object.values(charges).reduce((a,b) => a+b)
function spend({threshold, outputs}, residual) {
  const selector = grow([outputs.map(y => [0, y])]).y
  return Boolean(read(selector, {x: Number(residual > threshold)}))
}
assert(!spend(rule, rule.threshold))
assert(spend(rule, rule.threshold + 1))

function adaptive(log, inherited) {
  const extend = spend(rule, inherited.loss)
  let m = inherited, cost = inherited.cost + overhead
  if (extend) {
    const rest = fitMenu(log, others)
    // The same 11 units per receipt were paid when fitting the first triple.
    // Allocate the first candidate's comparison slot here to the final choice.
    cost += rest.cost - 11 * log.length
    if (rest.loss < inherited.loss) m = rest
  }
  return {extend, model: {...m, cost}}
}

function trial(data, swap) {
  const log = receipts(data.log, swap)
  const never = fitMenu(log, [gene], copy)
  const {extend, model: gate} = adaptive(log, never)
  const always = fitMenu(log, triples, copy)
  const blind = fitMenu(log, [flat])
  const models = {price: blind, never, always, gate}
  const out = {extend, residual: never.loss, arms: {}}
  for (const [name, m] of Object.entries(models)) {
    assert(m.cost <= balance)
    const {held, buys} = score(data.test, swap, m)
    out.arms[name] = {cols: m.cols.join(''), cost: m.cost, held, buys,
      net: held - m.cost - (out.arms.price?.held ?? held) + blind.cost}
  }
  const reference = extend ? always : never
  assert.equal(gate.cost, reference.cost + overhead)
  assert.equal(gate.loss, reference.loss)
  assert.deepEqual(gate.cols, reference.cols)
  return out
}

const rows = []
for (let seed = 38; seed <= 49; seed++) {
  const data = sample(seed, false)
  for (const swap of [0, 1, 2, 3]) rows.push({seed, swap, ...trial(data, swap)})
}
const record = rows.map(r => JSON.stringify(r)+'\n').join('')
const sha256 = createHash('sha256').update(record).digest('hex')
assert.equal(sha256, 'bb915242101d7ec6aa83dd78fb6df6832b7a0be5592b72021ae6bc04181da420')
const mean = xs => xs.reduce((a, b) => a + b) / xs.length
const intact = rows.filter(r => !r.swap), moved = rows.filter(r => r.swap)
const misses = moved.filter(r => !r.extend)
const falseAlarms = intact.filter(r => r.extend)
assert.equal(misses.length, 5)
assert.equal(falseAlarms.length, 1)
assert(misses[0].residual < falseAlarms[0].residual)
const report = Object.keys(rows[0].arms).map(name => {
  const net = r => r.arms[name].net
  const unchanged = mean(intact.map(net)), changed = mean(moved.map(net))
  return {name, unchanged, changed, equalViews: mean(rows.map(net)), equalChange: (unchanged + changed)/2,
    winsIntact: intact.filter(r => net(r) > 0).length, winsMoved: moved.filter(r => net(r) > 0).length}
})
if (process.argv.includes('--rows')) process.stdout.write(record)
else {
  console.log({fundingSeed, balance, rule, charges, overhead, parentBest: parent.m.loss,
    parentPrice: parent.blind.loss, extraFit: parent.blind.cost, sha256})
  console.table(report)
  const gateMeans = report.find(r => r.name === 'gate')
  console.log({misses: misses.length, falseAlarms: falseAlarms.length,
    rechargingParentPriceFit: {
      equalViews: gateMeans.equalViews - parent.blind.cost,
      equalChange: gateMeans.equalChange - parent.blind.cost
    }})
  console.table(rows.map(({seed, swap, extend, residual, arms: {gate, never, always}}) =>
    ({seed, swap, extend, residual, cols: gate.cols, gate: gate.net, never: never.net, always: always.net})))
}
