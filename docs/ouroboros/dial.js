import {grow,read} from './learner.js'
import {predict} from './panel.js'
import {checkpoint} from './dial-data.js'

export const profiles={Rest:0,Reflex:4,Observe:80,Thrifty:300,Balanced:800,Deep:1300}
export const prices=[200,450,700,950,1200]
export const penalties=[500,1000,2000]

// Receipt per action: sample count, balance before fines and price, mistakes.
// Combine positive counts only when the first correction settles later jobs.
export function compile({receipts},instant,fine,price){
  const pool=receipts.slice(1).reduce((a,b)=>a.map((row,i)=>row.map((v,j)=>v+b[i][j])))
  const gains=receipts.map((group,k)=>{
    const [wait,buy]=(instant && k?pool:group).map(([n,b,e])=>(b-fine*e)/n)
    return buy-wait
  })
  // The compiler's state pins and input pin encode three comparisons here.
  const table=Array.from({length:4},(_,q)=>[0,1].map(x=>[0,+(gains[(q>>1)+(q&1)+x]>price)]))
  return {tree:grow(table).y,gains}
}
export const policies={}
for(const [clock,model] of checkpoint.entries())
  for(const fine of penalties)for(const price of prices)
    policies[[clock,fine,price]]=compile(model,clock,fine,price)

function selectAction(pair,cap,price,instant,fine){
  if(cap<4)return ['idle',0,'Rest',[]]
  if(cap<80)return ['zero',0,'Dark reflex',[]]
  // Keep the original reservation: price + 81 for purchase and 16 for valuation.
  if(cap<price+97)return ['passive',0,'Wait for feedback',[]]
  const {tree}=policies[[+instant,fine,price]]
  const {cols,fn}=checkpoint[+instant]
  const path=[]
  function compare(i){
    const x=cols[i]
    path.push(x)
    return +fn[2*Number(pair[0][x])+Number(pair[1][x])]
  }
  // Lazy access is important. Computing the three bits upfront loses the saving.
  const buy=read(tree,{
    get '~s0'(){return compare(0)},
    get '~s1'(){return compare(1)},
    get x(){return compare(2)}
  })
  return [buy?'active':'passive',1+4*path.length,buy?'Buy a reading':
    path.length?'Decline the price':'Skip all three comparisons',path]
}

export function round(pair,truth,cap,price,instant,fine=1000){
  const [mode,thinking,reason,path]=selectAction(pair,cap,price,instant,fine)
  const r=predict(pair,x=>+truth[x],cap-thinking,mode,{ask:price,immediate:instant})
  const spent=cap-r.credit
  if(spent>cap || spent!==thinking+Object.values(r.costs).reduce((a,b)=>a+b,0))
    throw Error('Meter mismatch')
  const errors=r.outputs.filter((v,j)=>v!==+truth[j+1]).length
  const jobs=r.outputs.length
  return {pair,truth,cap,price,instant,fine,mode,reason,path,spent,errors,jobs,
    net:jobs*500-errors*fine-spent,query:r.q,outputs:r.outputs,ledger:{thinking,...r.costs}}
}
