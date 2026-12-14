import {profiles,round,prices} from './dial.js'

const timing=document.querySelector('#timing')
const penalty=document.querySelector('#penalty')
const sweep=document.querySelector('#sweep')
const words=Array.from({length:16},(_,i)=>i.toString(2).padStart(4,'0'))
function compareProfiles(){
  sweep.replaceChildren()
  for(const [name,cap] of Object.entries(profiles)){
    let work=0,saved=0,errors=0
    for(const a of words)for(const b of words)if(a<b)
      for(const truth of [a,b])for(const price of prices){
        const r=round([a,b],truth,cap,price,!!timing.selectedIndex,+penalty.value)
        work+=r.spent
        errors+=r.errors
        if(r.ledger.thinking) saved+=16-r.ledger.thinking
      }
    const row=sweep.insertRow()
    for(const value of [name,work,saved,cap?errors:'—'])
      row.insertCell().textContent=value.toLocaleString('en-US')
  }
}
timing.onchange=penalty.onchange=compareProfiles
compareProfiles()
