import fs from 'node:fs'
import assert from 'node:assert/strict'
import {organ} from '../volumes/ouro_english.mjs'
import {mirror,original,port} from '../docs/ouroboros/learner.js'
const {mesh,words,saved,planes,indexed,addresses}=JSON.parse(fs.readFileSync(0,'utf8'))
const bits=[0,1], colors=['red','blue']
const split=port('child',mirror(original).tree)
const families=[...new Set(words.map(r=>r.parent))]
const bank=(n,exam)=>words.filter(r=>r.parent===families[n] && r.exam===exam)
const lex=words.slice().sort((x,y)=>y.word.length-x.word.length)
// A public noun lexicon and generic word addresses. No color extraction.
const vocabulary=new Map(addresses)
function address(s){
  if(!indexed)return [...s].reduce((h,c)=>(31*h+c.charCodeAt(0))%(25*planes),0)
  if(!vocabulary.has(s))vocabulary.set(s,vocabulary.size)
  assert(vocabulary.size<=25*planes)
  return vocabulary.get(s)
}
function sense(line,swap=false){
  const text=' '+line.toLowerCase().replace(/[.,!?]/g,'')+' '
  const inlets=[]
  let rest=text
  for(const entry of lex){
    const key=' '+entry.word+' '
    if(!rest.includes(key))continue
    rest=rest.replace(key,' ')
    const n=families.indexOf(entry.parent)
    inlets.push(swap?bank(n^1,true)[0].cue:entry.cue)
  }
  const channels=text.trim().split(/ +/).map(address)
  return {inlets,channels}
}
function line(noun,c,exam){
  return exam?'I went with '+colors[c]+' for the '+noun+'.':
    'Please paint the '+noun+' '+colors[c]+'.'
}
function* dialogs(exam,cross=false){
  for(const base of [0,2])for(const x of bank(base,exam))for(const y of bank(cross?3-base:base+1,exam))
    for(const a of bits)for(const b of bits)for(const order of bits){
      const say=(n,c)=>cross?'The '+n+' should be '+colors[c]+' now.':line(n,c,exam)
      const lines=[say(x.word,a),say(y.word,b)]
      yield {lines:order?lines.reverse():lines,values:[a,b],order,base}
    }
}
function digest(body,lines,arm='intact',feedback=null,rule='add'){
  for(const line of lines)body.hear(sense(line,arm==='swap'),arm==='cut')
  const bit=body.finish()
  body.end(feedback,rule)
  return bit
}
function train(twin){
  const body=organ(mesh,planes)
  for(const {lines,values} of dialogs(false))digest(body,lines,'intact',values[twin])
  return body.save()
}
// Allocate vocabulary addresses without using labels. Novel words get fresh slots.
if(process.argv[2]==='train'){
  for(const {lines} of dialogs(false))lines.forEach(s=>sense(s))
  console.log(JSON.stringify({saved:bits.map(train),addresses:[...vocabulary]}))
}else if(process.argv[2]==='stream'){
  const b=organ(mesh,planes,saved[0])
  const examples=words.filter(r=>families.indexOf(r.parent)%2===0).map(r=>{
    const lines=bits.map(c=>line(r.word,c,r.exam))
    const signals=lines.map(s=>digest(b,[s]))
    const folded=digest(b,lines)
    return {exam:r.exam,lines,signals,folded}
  })
  console.log(JSON.stringify(examples))
}else{
  const result={}
  for(const arm of ['intact','cross','swap','cut','blank']){
    const brains=saved.map(w=>organ(mesh,planes,arm==='blank'?undefined:w))
    let correct=0,total=0,quiet=0,opposite=0,distinct=0
    for(const {lines,values} of dialogs(true,arm==='cross')){
      const answer=brains.map(b=>digest(b,lines,arm))
      for(const i of bits){
        total++
        correct+=answer[i]===values[i]
        quiet+=answer[i]===null
      }
      if(values[0]!==values[1]){
        distinct++
        opposite+=!answer.includes(null)&&split(...answer)&&answer[0]===values[0]
      }
    }
    result[arm]={correct,total,quiet,opposite,distinct}
  }
  // Ouroboros tests which single change separates otherwise matched histories.
  const changes=[0,0]
  let pairs=0
  for(const twin of bits){
    const b=organ(mesh,planes,saved[twin])
    for(const {lines,values,order} of dialogs(true)){
      const first=digest(b,lines)
      for(const i of bits){
        const copy=lines.slice()
        copy[i^order]=copy[i^order].replace(colors[values[i]],colors[1-values[i]])
        const next=digest(b,copy)
        if(first!==null&&next!==null)changes[i^twin]+=split(first,next)
      }
      pairs++
    }
  }
  result.flips={changes,pairs}
  const b=organ(mesh,planes,saved[0])
  const correction=colors.map((_,c)=>line(bank(0,true)[0].word,c,true))
  result.reversal=[digest(b,correction),digest(b,correction.reverse())]
  assert.equal(...result.reversal)
  if(indexed){
    assert.equal(result.intact.correct,128)
    assert.equal(result.cross.correct,128)
    assert.equal(result.swap.opposite,0)
    assert.equal(result.blank.quiet,128)
    assert.equal(result.cut.quiet,128)
    assert.deepEqual(changes,[128,0])
    // Fork the frozen learners. Same lessons again, only the outcome changes.
    for(const mode of ['add','mistake','delta']){
      let correct=0,quiet=0,total=0,before=0
      for(const twin of bits){
        const body=organ(mesh,planes,mode==='delta'?undefined:saved[twin])
        if(mode==='delta'){
          for(const {lines,values} of dialogs(false))digest(body,lines,'intact',values[twin],mode)
        }
        for(const {lines,values} of dialogs(true,true)){
          if(values[0]!==values[1])before+=digest(body,lines)===values[twin]
        }
        for(const {lines,values} of dialogs(false)){
          digest(body,lines,'intact',values[1-twin],mode)
        }
        const frozen=organ(mesh,planes,body.save())
        for(const {lines,values} of dialogs(true,true)){
          if(values[0]===values[1])continue
          const pick=digest(frozen,lines)
          correct+=pick===values[1-twin]
          quiet+=pick===null
          total++
        }
      }
      result[mode]={before,correct,quiet,total}
    }
  }
  if(indexed){
    // Fresh control: change only the first pair and leave the other unrehearsed.
    const selective=[0,0]
    for(const twin of bits){
      const body=organ(mesh,planes)
      for(const {lines,values} of dialogs(false))digest(body,lines,'intact',values[twin],'delta')
      for(const {lines,values,base} of dialogs(false)){
        if(base===0)digest(body,lines,'intact',values[1-twin],'delta')
      }
      const frozen=organ(mesh,planes,body.save())
      for(const {lines,values,base} of dialogs(true)){
        if(values[0]===values[1])continue
        selective[base/2]+=digest(frozen,lines)===values[base===0?1-twin:twin]
      }
    }
    result.selective=selective
  }
  console.log(JSON.stringify(result))
}
