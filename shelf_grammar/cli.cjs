// node shelf_grammar/cli.cjs SHELF [TREE [FRAMES]]
const fs=require('node:fs')
const generate=require('../docs/grammar/core.js')
const read=file=>JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))
const [file,genome,frames]=process.argv.slice(2)
try {
  const lang=generate(read(file))
  const out={...lang.spec,reference:lang.reference,witness:lang.example}
  out.tests=lang.spec.examples.map(({tree,type})=>{
    const frame=Object.fromEntries(Object.entries(out.shelf.inputs).map(([k,t])=>[k,out.shelf.types[t][0]]))
    return {tree,type,frame,smoke:lang.compile(tree,type).step(frame).value}
  })
  if(genome) {
    const tree=read(genome), live=lang.compile(tree)
    out.organism=live.nodes
    out.run=frames?read(frames).map(live.step):[]
  }
  console.log(JSON.stringify(out,null,2))
} catch(e) {console.error(e.message);process.exitCode=1}
