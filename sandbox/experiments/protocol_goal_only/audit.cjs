const fs = require('node:fs'), assert = require('node:assert/strict')
const src = fs.readFileSync(__dirname+'/astra_7bd319.cjs','utf8')
function run(code) {
  let result
  require('node:vm').runInNewContext(code,{console:{log:s=>result=JSON.parse(s)}})
  return result
}
const original = run(src)
assert.deepEqual(original,require('./astra_7bd319.json'))
console.log('Full replay matched',original.summary, original.runs[29])
// Each model and game has its own RNG. Preserve initial embeddings and every game seed.
assert.equal(src.split('t<12000').length,2)
const control = run(src.replace('t<12000','t<0'))
console.log('No language training',control.summary)
console.log('Seed, trained alternate correct, random seen correct, random alternate correct')
for (const t of original.runs) {
  const c=control.runs[t.seed]
  console.log(t.seed,4*t.held.accuracy,4*c.seen.accuracy,4*c.held.accuracy)
}
