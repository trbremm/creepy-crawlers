import {execFileSync} from "node:child_process"
import assert from "node:assert/strict"
import {histories, separate} from "../docs/dreamwalker/mind.js"

const groups = JSON.parse(execFileSync("python", ["-B", "-m", "socket_eye.fixture"]))
const counts = {}, samples = []
const fit = (bank, first, replies) => bank.filter(r => first.every((i,j) => r[i] === replies[j]))
for (const {bank, tests, target, private: secret} of groups) {
  const ordinary = bank.slice(0,4).map(x=>x.bits)
  const expanded = [...new Set(bank.map(x=>x.bits))]
  assert.equal(expanded.length,6)
  for (const {adapter,mode,here,other} of tests) {
    for (const first of [[0,1],[0,2]]) {
      const replies = first.map(i=>here.bits[i])
      const closed = fit(ordinary, first, replies)
      assert.equal(closed.length,1)
      assert.equal(separate(closed),undefined)
      const guess = closed[0]
      const open = fit(expanded, first, replies)
      const next = separate(open)
      const i = histories.indexOf(next)
      const tally = counts[mode] ??= {n:0, noSplit:0, caught:0, wrongRequest:0, fixed10:0,
                                      fixed11:0, allFour:0, swapRequest:0, probes:0, steps:0}
      tally.n++
      tally.noSplit += +(i<0)
      tally.caught += +(i>=0 && here.bits[i]!==guess[i])
      tally.wrongRequest += +(i>=0 && other.bits[i]!==guess[i])
      tally.fixed10 += +(here.bits[2]!==guess[2])
      tally.fixed11 += +(here.bits[3]!==guess[3])
      tally.allFour += +(here.bits!==guess)
      // Preserve the opposite stored pair and change only the requested address.
      tally.swapRequest += +(other.bits[first[1]]===replies[1])
      const cost = 2 + +(i>=0)
      tally.probes += cost
      tally.steps += cost * here.steps
      if (target===0 && secret===0 && adapter==="A") {
        samples.push({mode,first:first.map(j=>histories[j]),replies,guess,open,next:next??null,
                      actual:here.bits,oppositeRequest:other.bits})
      }
    }
  }
}
console.log(JSON.stringify({bankSteps:groups.map(g=>g.bank.reduce((s,r)=>s+4*r.steps,0)),
                            counts,samples}, null, 2))
assert.deepEqual(counts.intact,counts.restored)
for (const mode of ["intact","cold","left","right","restored"]) {
  const x = counts[mode], cold = mode==="cold", healthy = ["intact","restored"].includes(mode)
  assert.equal(x.n,32)
  assert.equal(x.caught,cold?32:0)
  assert.equal(x.noSplit,cold?0:16)
  assert.equal(x.fixed10,cold?16:0)
  assert.equal(x.fixed11,cold?32:0)
  assert.equal(x.wrongRequest,healthy?16:cold?32:0)
  assert.equal(x.allFour,cold?32:0)
  assert.equal(x.swapRequest,healthy?0:32)
  assert.equal(x.steps,40*x.probes)
}
