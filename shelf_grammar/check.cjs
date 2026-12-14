const assert=require('node:assert/strict')
const fs=require('node:fs'), crypto=require('node:crypto')
const make=require('../docs/grammar/core.js')
const {fold,unfold}=require('../docs/grammar/fold.js')
const source=fs.readFileSync(require.resolve('../docs/grammar/core.js'))
// The only post-transfer change is naming the root in diagnostics.
const normalized=source.toString().replaceAll('\r\n','\n')
const digest=s=>crypto.createHash('sha256').update(s).digest('hex')
const hash=digest(normalized)
const frozen=digest(normalized.replace("grow(tree,target,'root')","grow(tree,target)"))
assert.equal(frozen,'707adc45e1e03fca1fae58a8004f23b927034b12d8baf8ad5e8e98f569491bf9')
const bytes=x=>Buffer.byteLength(JSON.stringify(x))
const writer=require('./writer.json'), sign=require('./sign.json'), follow=require('./follow.json')
const third=require('./third.json'), thirdTree=require('./third_tree.json')
const frames=sign.types.sign.flatMap(x=>sign.types.sign.map(y=>({x,y})))
const sequences=frames.flatMap(a=>frames.flatMap(b=>frames.map(c=>[a,b,c])))
function signs(tree,initial=false) {
  const org=make(sign).compile(tree)
  let hit=0
  for(const seq of sequences) {
    org.reset()
    let m=false, correct=true
    for(const frame of seq) {
      const x=+frame.x,y=+frame.y
      m=initial?(!y && (!!x||m)):(!(x*y) && (!!y||m))
      const expected=initial?(m?x*y:-y):(m?-x:x)
      if(org.step(frame).value!==String(expected)) correct=false
    }
    hit+=Number(correct)
  }
  return hit
}
assert.equal(signs(writer.initial,true),729)
assert.equal(signs(['neg','y'],true),729)
assert.equal(signs(writer.sign),729)
const all={sign,follow,third}
const report={hash,frozen,coreBytes:Buffer.byteLength(normalized),initialShortcut:729}
for(const [key,s] of Object.entries(all)) {
  const lang=make(s), tree=writer[key]??thirdTree
  const paths=lang.compile(tree).nodes.map(n=>n.path)
  assert.equal(paths.at(-1),'root')
  assert.equal(new Set(paths).size,paths.length)
  const cases=key==='sign'?null:require(key==='follow'?'./oracle.json':'./third_cases.json')
  const score=t=>{
    if(!cases) return signs(t)
    const run=lang.compile(t)
    return cases.filter(([f,y])=>run.step(f).value===y).length
  }
  const total=cases?.length??729
  assert.equal(score(tree),total)
  for(const e of lang.spec.examples) lang.compile(e.tree,e.type)
  const edits=lang.edits(tree), neutral=edits.filter(t=>score(t)===total).length
  const weak=key==='sign'?'x':lang.example, base=score(weak)
  const change=lang.edits(weak).map(t=>score(t)-base)
  report[key]={total,metadataBytes:bytes(s),tableBytes:bytes(s.parts.map(p=>p.table)),genomeBytes:bytes(tree),
    depth2:String(lang.count(2)),erased:String(lang.count(2,true)),edits:edits.length,neutral,destructive:edits.length-neutral,
    weak,base,trials:change.length,beneficial:change.filter(x=>x>0).length}
}
const oracle=require('./oracle.json')
const reversed=['path',writer.follow[2],writer.follow[1]]
const renamed={...follow,parts:follow.parts.toReversed().map(p=>({...p,id:p.id==='path'?'zip':p.id}))}
const other=make(renamed).compile(['zip',...writer.follow.slice(1)])
for(const [f,y] of oracle) assert.equal(other.step(f).value,y)
const swapped=make(follow).compile(reversed)
report.swapErrors=oracle.filter(([f,y])=>swapped.step(f).value!==y).length
assert(report.swapErrors>0)
// Enumerate the complete depth-two population to score a uniform random draw exactly.
const candidates=['first','second'].flatMap(a=>['first','second'].map(b=>['path',['hear',a,'needs'],['hear',b,'needs']]))
report.population=candidates.map(t=>{const r=make(follow).compile(t);return oracle.filter(([f,y])=>r.step(f).value===y).length})
const cold=make(sign).compile(writer.sign)
const f={x:'1',y:'0'}
assert.equal(cold.step(f).value,'1')
cold.step({x:'0',y:'1'})
assert.equal(cold.step(f).value,'-1')
const missing=make({...follow,parts:follow.parts.slice(1)})
assert.equal(missing.count(3),0n)
assert.throws(()=>missing.compile(writer.follow),/missing gene/)
assert.throws(()=>make(follow).compile(['path','first','second']),/needs link/)
assert.throws(()=>make({...sign,parts:[{...sign.parts[0],table:[]}]}),/rows/)
assert.throws(()=>make(sign).compile(['*',32,'neg',['*',32,'neg',['*',32,'times','x',['*',32,'neg','x']]]]),/256/)
assert.throws(()=>fold(sign,writer.sign,'memo',make),/forget/)
const repeated=['*',8,'neg','x']
const expansion=make(sign).compile(repeated)
assert.equal(expansion.nodes.length,9)
for(const frame of frames) assert.equal(expansion.step(frame).value,frame.x)
const promoted=fold(follow,writer.follow,'pair',make)
const saved=promoted.shelf.parts.at(-1)
assert.deepEqual(unfold(saved,promoted.tree),writer.follow)
const short=make(promoted.shelf).compile(promoted.tree)
for(const [frame,y] of oracle) assert.equal(short.step(frame).value,y)
report.fold={before:bytes(writer.follow),after:bytes(promoted.tree),cost:bytes(saved),depth1:String(make(promoted.shelf).count(1))}
const second=fold(promoted.shelf,promoted.tree,'nested',make)
assert.deepEqual(unfold(second.shelf.parts.at(-1),second.tree),promoted.tree)
const rails=require('./rails.json')
const pair=['*',2,'X','pin']
function readBoth(tree) {
  const live=make(rails).compile(tree)
  return ['0','1'].map(pin=>live.step({pin}).value).join('')
}
report.rails=['I','X'].map(k=>[readBoth(['*',2,k,'pin']),readBoth([k,['Z','pin']])])
assert.deepEqual(report.rails,[['01','00'],['01','11']])
// Probe which repeated operators can generate new functions by serial growth.
report.powers=rails.parts.map(p=>[p.id,...[1,2,3].map(n=>readBoth(['*',n,p.id,'pin']))])
const clock=performance.now()
const bench=make(sign).compile(writer.sign)
for(let i=0;i<10000;i++) bench.step(frames[i%frames.length])
console.error('10,000 traced sign ticks in ms',performance.now()-clock)
console.log(JSON.stringify(report,null,2))
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(report,null,2)+'\n')
fs.writeFileSync(__dirname+'/../docs/grammar/samples.js','const samples = '+JSON.stringify(
  Object.entries({...all,rails}).map(([key,shelf],i)=>({shelf,tree:writer[key]??[,,thirdTree,pair][i],
    frame:[f,{first:'hunt',second:'seek',needs:'000'},{world:'010',question:'AB'},{pin:'0'}][i]})),null,2)+'\n')
