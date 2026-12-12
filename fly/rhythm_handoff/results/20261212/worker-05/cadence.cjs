'use strict'
module.exports=()=>{
  let age=Infinity, previous=0, run=0
  return ({pulse,dt})=>{
    age+=dt
    if(age>.19){previous=0;run=0}
    if(pulse){
      const gap=age>=.04 && age<=.17 ? (age<.098?1:2):0
      run=gap===0?0:previous && previous!==gap?Math.min(3,run+1):1
      previous=gap
      age=0
    }
    return Number(run===3)
  }
}

