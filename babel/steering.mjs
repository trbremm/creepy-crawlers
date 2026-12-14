import assert from 'node:assert/strict'
import '../docs/frankenbolt/parts.js'
import '../docs/frankenbolt/live.js'
import {loadRobot} from '../volumes/robot.mjs'

const step=loadRobot(process.argv[2],'frankenbolt')
function firstDifference(parked) {
  step.reset()
  const ref=new Franken.World('fixed'), lamp=new Franken.Lamp()
  const twin=FrankenParts.createTwin({start:[.32,.825]})
  for (let t=0;t<400;t++) {
    ref.parked=parked.includes(t)
    const expected=ref.tick(lamp.sample(t))
    const cmd=step({...twin.observe(),park:ref.parked},t)
    if ((cmd.heading ? -cmd.speed : cmd.speed)!==(expected.drive || 0)) return t
    for (let j=0;j<40;j++) twin.step(cmd)
    const obs=twin.observe()
    assert.equal(obs.position[0],expected.x)
    assert.equal(obs.velocity[0],expected.velocity)
  }
  return null
}
console.log(JSON.stringify([firstDifference([]),firstDifference([8,24,80])]))
