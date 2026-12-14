import {readFileSync} from "node:fs"
import assert from "node:assert/strict"
import "../docs/frankenbolt/parts.js"
import "../docs/frankenbolt/live.js"
import {verify, prepare, createStepper} from "../volumes/engine.mjs"

const boards = JSON.parse(readFileSync(0, "utf8"))
for (const runs of Object.values(boards)) verify({version:1, runs})
const program = key => boards[key][0].program
const cold = program("cold")
const slot = name => {
  const i = cold.names.indexOf("root/" + name)
  assert.ok(i >= 0)
  return i
}
const patches = {}
for (const [name, dest] of [["spare","word/s0"], ["wrong","word/s1"]]) {
  const other = program(name)
  assert.deepEqual({...other, steps:[]}, {...cold, steps:[]})
  const changed = cold.steps.flatMap((step,i) =>
    JSON.stringify(step) === JSON.stringify(other.steps[i]) ? [] : [i])
  assert.equal(changed.length, 1)
  const [i] = changed
  assert.equal(cold.steps[i][0], slot(dest))
  patches[name] = {i, step:prepare(other, []).steps[i]}
}

function experiment(mode, parks) {
  const twin = FrankenParts.createTwin({start:[.32,.825]})
  const p = prepare(mode === "healthy" ? program("spare") : cold, [])
  p.outputs.push(slot("heading/reverse"), slot("word/b0"))
  let step = createStepper(p)
  let alarm = null, swap = null
  const rows = []
  for (let t=0;t<400;t++) {
    if (t === swap) {
      // Only a constant at one addressed select changes. The same stepper
      // still holds its private history, signed ring phase and heading.
      const {i, step:replacement} = patches[mode==="wrong" ? "wrong" : "spare"]
      p.steps[i] = replacement
      if (mode === "restart") step = createStepper(p)
    }
    const [drive, reverse, sent] = step([
      [cold.inputs.x_m[0], twin.observe().position[0]],
      [cold.inputs.park[0], parks.includes(t)]
    ])
    const badPush = drive !== 0 && (drive < 0) !== reverse
    if (alarm === null && (mode === "wire" || mode === "healthy" ? sent !== reverse : badPush)) {
      alarm = t
      if (mode !== "none") swap = t + (mode === "late" ? 9 : 1)
    }
    const command = {heading:drive < 0 ? Math.PI : 0, speed:Math.abs(drive)}
    for (let j=0;j<40;j++) twin.step(command)
    const obs = twin.observe()
    rows.push({drive,x:obs.position[0],velocity:obs.velocity[0],badPush})
  }
  return {alarm,swap,rows}
}

// No reference data are available to the controllers.
function score({alarm,swap,rows}, parks) {
  const ref = new Franken.World("fixed"), lamp = new Franken.Lamp()
  let previous = 0
  const turns = [], misses = [], motion = [], bad = [], phase = []
  rows.forEach(({drive,x,velocity,badPush}, t) => {
    ref.parked = parks.includes(t)
    const expected = ref.tick(lamp.sample(t))
    if (drive !== (expected.drive || 0)) misses.push(t)
    if (x !== expected.x || velocity !== expected.velocity) motion.push(t)
    if (badPush) bad.push(t)
    if (drive) {
      if (previous && previous !== drive) turns.push(t)
      previous = drive
      if (t % 8) phase.push(t)
    }
  })
  const span = a => [a.length,a[0]??null,a.at(-1)??null]
  return {alarm,swap,turns,drive:span(misses),motion:span(motion),bad:span(bad),phase:span(phase)}
}
const runs = []
for (const parks of [[],[8,24,80]]) {
  const episodes = {}
  for (const mode of ["none","wrong","restart","late","repair","wire","healthy"])
    episodes[mode] = experiment(mode,parks)
  runs.push({parks,steps:cold.steps.length, ...Object.fromEntries(
    Object.entries(episodes).map(([k,v])=>[k,score(v,parks)]))})
}
for (const r of runs) {
  const first = r.parks.length ? 160 : 136
  const exact = [0,null,null]
  assert.equal(r.none.alarm,first)
  assert.deepEqual(r.none.turns,[])
  assert.deepEqual(r.wrong.turns,[first+8])
  assert.equal(r.restart.turns[0],first+1)
  assert.equal(r.restart.phase[1],first+1)
  assert.deepEqual(r.repair.turns,[first+8,first+152])
  assert.deepEqual(r.repair.bad,[1,first,first])
  assert.deepEqual(r.repair.drive,[3,first,first+144])
  assert.deepEqual(r.repair.phase,exact)
  assert.deepEqual(r.late.bad,[2,first,first+8])
  assert.deepEqual(r.late.turns,[first+16,first+168])
  for (const mode of ["none","wrong","restart","late","repair"])
    assert.deepEqual(r[mode].motion,[400-first,first,399])
  assert.equal(r.healthy.alarm,null)
  assert.equal(r.wire.alarm,first-6)
  assert.equal(r.wire.swap,first-5)
  for (const mode of ["healthy","wire"]) {
    assert.deepEqual(r[mode].drive,exact)
    assert.deepEqual(r[mode].motion,exact)
  }
}
console.log(JSON.stringify(runs))
