import {readFileSync} from "node:fs"
import assert from "node:assert/strict"
import "../docs/frankenbolt/parts.js"
import {verify, prepare, createStepper} from "../volumes/engine.mjs"

const boards = JSON.parse(readFileSync(0, "utf8"))
for (const runs of Object.values(boards)) verify({version:1, runs})
const cold = boards.cold[0].program, healthy = boards.adapted[0].program
assert.deepEqual({...cold, steps:[]}, {...healthy, steps:[]})
assert.deepEqual(Object.keys(cold.inputs), ["x_m","park"])
assert.deepEqual(Object.keys(cold.outputs), ["drive_mps"])

// A supplied maintenance instruction, the same for every subject. Only the
// installer sees a slot. The diagnostic can only issue a public step.
const diff = cold.steps.flatMap((s, i) =>
  JSON.stringify(s) === JSON.stringify(healthy.steps[i]) ? [] : [i])
assert.equal(diff.length, 1)
const [slot] = diff
const spare = prepare(healthy, []).steps[slot]

function controller(program) {
  const p = prepare(program, [])
  let tick = createStepper(p)
  return {
    drive(x, park) {
      return tick([[program.inputs.x_m[0],x], [program.inputs.park[0],park]])[0]
    },
    install(restart) {
      p.steps[slot] = spare
      if (restart) tick = createStepper(p)
    }
  }
}

function roll(program, parks, arm) {
  const twin = FrankenParts.createTwin({start:[.32,.825]})
  const live = controller(program)
  const rows = []
  let patch = null
  for (let t=0;t<400;t++) {
    if (patch === t) live.install(arm === "restart")
    const x = twin.observe().position[0], park = parks.includes(t)
    const drive = live.drive(x, park)
    if (t === 0 && arm !== "passive") {
      const probe = controller(program).drive
      // Only the two advertised deterministic variants are in scope.
      if (probe(2.5, false) > 0) patch = 1
    }
    const cmd = {heading:drive < 0 ? Math.PI : 0, speed:Math.abs(drive)}
    for (let i=0;i<40;i++) twin.step(cmd)
    const obs = twin.observe()
    rows.push({x,park,drive,end:obs.position[0],velocity:obs.velocity[0]})
  }
  return {patch,rows}
}

function compare(run, reference) {
  const differences = each => {
    const ticks = run.rows.flatMap((r,i) => each(r,reference.rows[i]) ? [i] : [])
    return {count:ticks.length,first:ticks[0] ?? null}
  }
  return {
    patch:run.patch,
    observation:differences((a,b) => a.x !== b.x || a.park !== b.park),
    drive:differences((a,b) => a.drive !== b.drive),
    motion:differences((a,b) => a.end !== b.end || a.velocity !== b.velocity)
  }
}

const cases = [[], [8,24,80], [16,40,104,144]]
const trials = cases.map(parks => ({parks, good:roll(healthy,parks,"passive"),
                                   bad:roll(cold,parks,"passive")}))
const passive = trials.map(({good,bad}) => compare(bad,good))
assert.deepEqual(passive.slice(0,2).map(r => r.drive.first), [136,160])
for (const r of passive) assert.ok(r.observation.first > r.drive.first)

function question(x, park) {
  return [healthy, cold].map(program => {
    const copy = controller(program)
    return Array.from({length:9}, (_,t) => copy.drive(t ? 1 : x, !t && park))
  })
}
const center = question(1, false)
assert.deepEqual(center[0], center[1])
const right = question(2.5, false)
assert.ok(right[0][0] < 0 && right[1][0] > 0)
const parked = question(2.5, true)
assert.deepEqual(parked[0].slice(0,8), parked[1].slice(0,8))
assert.ok(parked[0][8] < 0 && parked[1][8] > 0)

const results = trials.map(({parks,good},i) => {
  const preserved = compare(roll(cold,parks,"keep"),good)
  const sham = compare(roll(healthy,parks,"keep"),good)
  const restart = compare(roll(cold,parks,"restart"),good)
  assert.equal(preserved.patch,1)
  assert.equal(sham.patch,null)
  for (const r of [preserved,sham])
    for (const key of ["observation","drive","motion"]) assert.equal(r[key].count,0)
  assert.equal(restart.patch,1)
  assert.equal(restart.drive.first,1)
  return {parks,passive:passive[i],preserved,sham,restart}
})
console.log(JSON.stringify({steps:cold.steps.length,center,right,parked,results}))
