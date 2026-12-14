import {prices,penalties,profiles,policies,round} from '../docs/ouroboros/dial.js'
import {predict} from '../docs/ouroboros/panel.js'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const words=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
const summary=[]
for(const fine of penalties)for(const instant of [false,true])for(const [profile,cap] of Object.entries(profiles)){
  const s={fine,instant,profile,n:0,spent:0,saved:0,errors:0,buys:0,net:0}
  for(const a of words)for(const b of words)if(a<b)
    for(const truth of [a,b])for(const price of prices){
      const p=[a,b],r=round(p,truth,cap,price,instant,fine)
      // Independent unfurled decision consumes all three comparisons.
      const k=[1,2,3].filter(x=>a[x]!==b[x]).length
      const eligible=cap>=price+97
      const buy=eligible && policies[[+instant,fine,price]].gains[k]>price
      const mode=cap<4?'idle':cap<80?'zero':buy?'active':'passive'
      const ref=predict(p,x=>+truth[x],cap-(eligible?16:0),mode,{immediate:instant,ask:price})
      assert.equal(r.mode,mode)
      assert.equal(r.query,ref.q)
      assert.deepEqual(r.outputs,ref.outputs)
      assert.ok(r.spent<=cap-ref.credit && r.spent<=cap)
      assert.equal(cap-ref.credit-r.spent,eligible?16-r.ledger.thinking:0)
      s.n++;s.spent+=r.spent;s.saved+=cap-ref.credit-r.spent
      s.errors+=r.errors;s.net+=r.net;s.buys+=+(r.query!==null)
    }
  summary.push(s)
}
assert.deepEqual(summary,JSON.parse(readFileSync(new URL('./energy-results.json',import.meta.url))))
for(const fine of penalties)for(const instant of [false,true])for(const price of prices)
  for(let cap=0;cap<=1300;cap++)round(['0011','1100'],'1100',cap,price,instant,fine)
console.log('43,200 profile cases and 39,030 dial settings passed')
