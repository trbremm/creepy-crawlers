import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {family} from '../ouroboros/lazy_energy.mjs'
import {sample, fitMenu, flat, candidates, decide, settle} from '../ouroboros/energy_school.mjs'
import {scan} from './scan.mjs'

// Evaluation adapters for c952ed4e. Same interface as moving_jobs/trials.mjs.
function reserve(rows) {
  for (const row of rows) if (row.balance >= row.cost) return row
  throw Error('unfunded')
}
function view(pair, swap) {
  return pair.map(row => {
    const bits = [...row]
    ;[bits[0], bits[swap]] = [bits[swap], bits[0]]
    return bits.join('')
  })
}
function receipts(log, swap) {
  return log.map(({p, arm, net}) => ({p: view(p, swap), arm, net}))
}
function score(test, swap, m) {
  const blocks = [200, 1200].map(price => {
    let buys = 0, total = 0
    for (const pair of test) for (const truth of pair) {
      const {mode, cost} = decide(view(pair, swap), m, price)
      buys += Number(mode === 'active')
      total += settle(pair, truth, false, price, mode) - cost
    }
    return {buys, total}
  })
  return {buys: blocks.map(b => b.buys), held: 100 * (blocks[0].total + blocks[1].total)}
}

const {gene, balance, seed: fundingSeed} = reserve(family(false))
assert.equal(fundingSeed, 21)
assert.equal(balance, 2474986)
const copy = gene.fn.length + gene.cols.length * 2
assert.equal(copy, 10)
const triples = candidates(gene.fn).filter(m => m.cols.length === gene.cols.length)
const others = triples.filter(m => m.cols.join() !== gene.cols.join())
assert.equal(others.length, 3)

function extendFit(log, base, audit) {
  let best = base, cost = base.cost + audit.cost
  if (audit.extend) {
    const other = fitMenu(log, others)
    cost += other.cost - 11 * log.length // share collection, pay three fits
    if (other.loss < best.loss) best = other
  }
  return {...best, cost}
}

function trial(data, swap) {
  const log = receipts(data.log, swap)
  const never = fitMenu(log, [gene], copy)
  const short = scan(log, gene, 32), full = scan(log, gene)
  const models = {
    price: fitMenu(log, [flat]), never, always: fitMenu(log, triples, copy),
    short: extendFit(log, never, short), full: extendFit(log, never, full)
  }
  for (const [name, audit] of Object.entries({short, full})) {
    const reference = audit.extend ? models.always : never
    assert.deepEqual(models[name], {...reference, cost: reference.cost + audit.cost})
  }
  const arms = {}
  for (const [name, m] of Object.entries(models)) {
    assert(m.cost <= balance)
    const {held, buys} = score(data.test, swap, m)
    arms[name] = {cols: m.cols.join(''), cost: m.cost, held, buys,
      net: held - (arms.price?.held ?? held) - m.cost + models.price.cost}
  }
  return {short, full, arms}
}

// Published midpoint failure from #200. First check the loss for not paying.
const old = sample(38, false)
const inherited = fitMenu(receipts(old.log, 3), [gene], copy)
assert(inherited.loss < 236967419)
const control = trial(old, 3)
assert.equal(control.arms.never.net - 77, -523211) // old gate fee
assert.equal(control.arms.always.net, 184335)

const rows = []
for (let seed = 50; seed <= 61; seed++) {
  const data = sample(seed, false)
  for (const swap of [0, 1, 2, 3]) rows.push({seed, swap, ...trial(data, swap)})
}
const record = rows.map(r => JSON.stringify(r) + '\n').join('')
const sha256 = createHash('sha256').update(record).digest('hex')
assert.equal(sha256, '38e444d45f34962b0ae12126c67ee97c6ef180766d3e7fcfbd905b5181dd7f45')
const mean = xs => xs.reduce((a, b) => a + b) / xs.length
const intact = rows.filter(r => !r.swap), moved = rows.filter(r => r.swap)
assert.equal(moved.filter(r => !r.short.extend).length, 35)
assert(moved.every(r => r.full.extend))
assert(intact.every(r => !r.short.extend && !r.full.extend))
const report = Object.keys(control.arms).map(name => {
  const net = r => r.arms[name].net
  const unchanged = mean(intact.map(net)), changed = mean(moved.map(net))
  return {name, unchanged, changed, equalViews: mean(rows.map(net)), halfMoved: (unchanged + changed)/2,
    wins: rows.filter(r => net(r) > 0).length}
})
if (process.argv.includes('--rows')) process.stdout.write(record)
else {
  console.log({fundingSeed, balance, gene, control, sha256})
  console.table(report)
  for (const name of ['short', 'full']) {
    const misses = moved.filter(r => !r[name].extend)
    const falseAlarms = intact.filter(r => r[name].extend)
    const range = xs => [Math.min(...xs), mean(xs), Math.max(...xs)]
    console.log({name, misses: misses.length, falseAlarms: falseAlarms.length,
      noQualifying: misses.filter(r => !r[name].qualified).length,
      onlyOne: misses.filter(r => r[name].qualified === 1).length,
      movedRows: range(moved.map(r => r[name].seen)),
      intactCost: range(intact.map(r => r[name].cost)),
      movedCost: range(moved.map(r => r[name].cost)),
      firstMiss: misses[0] && JSON.stringify(misses[0])})
  }
}
