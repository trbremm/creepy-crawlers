const assert=require('node:assert/strict')
const fs=require('node:fs')
const make=require('../docs/grammar/core.js')
const {discoverFold}=require('../docs/grammar/memory.js')
const {unfold}=require('../docs/grammar/fold.js')
const silent=require('./silent.json'),wide=require('./wide.json')
const tree=['clause','cue'], delayed=['lag',tree]
const report={}
function test(key,shelf,t,horizon) {
  const result=discoverFold(shelf,t,'memory',make,horizon)
  const {audit}=result
  console.log(key,JSON.stringify({...audit,frames:undefined}))
  if(!result.shelf) {
    report[key]=audit
    return
  }
  const {origin,...gene}=result.shelf.parts.at(-1)
  assert.deepEqual(unfold({origin},result.tree),t)
  const alone=make({...shelf,parts:[gene]}).compile(result.tree)
  assert.equal(alone.nodes.length,2)
  report[key]={...audit,gene}
  return result
}
function trace(t,events) {
  const live=make(silent).compile(t)
  return events.map(cue=>live.step({cue}).value).join('')
}
for(const write of ['unless','stop']) {
  const path=['follow',write,'feedLight','feedBeetle']
  assert.equal(trace(tree,path),trace(tree,path))
  report[write]=trace(tree,path)
}
assert.equal(report.unless,'1001')
assert.equal(report.stop,'1000')
const first=test('silent',silent,tree)
assert(first)
assert.equal(first.audit.states,3)
assert(!test('short',silent,delayed,1))
assert(test('delayed',silent,delayed))
assert(test('wide',wide,tree))
// No actor-clearing experiment allowed. Test the original restricted task again.
function without(...events) {
  const subset=structuredClone(silent)
  const keys=subset.types.event
  subset.parts[0].table=subset.parts[0].table.filter((_,k)=>!events.includes(keys[k%keys.length]))
  subset.types.event=keys.filter(k=>!events.includes(k))
  return subset
}
assert.equal(test('two',without('follow'),tree).audit.states,2)
assert.equal(test('bothQuiet',without('follow','feedBeetle'),tree).audit.states,1)
const restricted=without('feedBeetle')
assert(test('restricted',restricted,tree))
assert(report.restricted.states<report.silent.states)
fs.writeFileSync(__dirname+'/memory_results.json',JSON.stringify(report,null,2)+'\n')
fs.writeFileSync(__dirname+'/../docs/grammar/silence.js','const silenceSample = '+JSON.stringify(
  {shelf:silent,tree,frame:{cue:'unless'}})+'\n')
