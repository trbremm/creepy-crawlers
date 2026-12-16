const pulse=require('./boundaries')
const rows=[]
for(const hz of [32,64,128])for(const source of [8,12]){
  const free=pulse(1,false,hz,source).trace,ring=pulse(1,true,hz,source).trace
  const times=[.00001,.001,.01].map(limit=>free.find((p,i)=>Math.abs(p[1]-ring[i][1])>=limit)[0])
  rows.push({hz,source,times})
}
console.log(rows)
require('fs').writeFileSync('return.json',JSON.stringify(rows,null,2))
