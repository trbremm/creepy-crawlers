import {record} from './family-data.js'

const el=id=>document.getElementById(id)
const units=n=>n.toLocaleString('en-US')
function show(){
  const family=record.families[el('family-clock').selectedIndex]
  const count=Number(el('children').value)
  const savings=family.skips.slice(0,count).reduce((a,b)=>a+b,0)
  const balance=family.balances[count-1]-(el('skip-reads').checked?0:savings)
  const trial=record.trials[Number(el('exchange').checked)][el('scope').selectedIndex]
  el('how-many').textContent=count
  el('funds').textContent=units(balance)+' relative to price alone.'
  el('budget').value=Math.max(0,balance)
  el('budget').max=family.cost
  el('fee').textContent='This fit costs '+units(trial.cost)+'.'
  const gap=trial.cost-balance
  el('invest').disabled=gap>0
  el('settled').textContent=gap>0?'Short by '+units(gap)+'.':'Enough to try it.'
  el('invest').onclick=()=>{
    el('invest').disabled=true
    el('settled').textContent='Now looking at '+trial.positions+'. The next life '+
      (trial.gain>0?'gained ':'lost ')+units(Math.abs(trial.gain))+
      ' against price alone, including the fit. New balance '+units(balance+trial.gain)+'.'
  }
}
for(const id of ['family-clock','children','scope','exchange','skip-reads'])el(id).oninput=show
el('rewind-family').onclick=show
show()
