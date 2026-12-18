// An internal one-way predictive projection on the far face of Voice.
// The signed prediction and local displacement compete for the same membrane.
// A vacant site accumulates evidence but transmits nothing.
import {tissue} from './voice.mjs'

export function temporal(board,saved,arm='local'){
  const sensor=tissue(board.mesh,saved?.sensor)
  const plane=predictionSheet(board,saved?.sheet,arm)
  function step(ports,cut={}){
    plane.forecast(cut)
    sensor.step(ports)
    return plane.sense(sensor.displacement(board.sites),cut)
  }
  return {step,save:()=>({sensor:sensor.save(),sheet:plane.save()})}
}

export function predictionSheet(board,saved,arm='local'){
  const {mesh,sites,edges,gene:g}=board,n=sites.length
  const zeros=m=>Array(m).fill(0)
  const near=sites.map((_,i)=>[i])
  for(const [a,b] of edges){near[a].push(b);near[b].push(a)}
  const candidates=near.map((row,i)=>Array.from({length:g.depth},(_,lag)=>
    (arm==='self'?[i]:row).map(source=>({lag,source}))).flat())
  const state=saved?structuredClone(saved):{
    traces:Array.from({length:g.depth},()=>zeros(n)),x:zeros(n),v:zeros(n),
    cells:candidates.map(row=>({credit:zeros(row.length),active:arm==='dense'?
      row.map((_,id)=>({id,w:0,age:0})):[],previous:0}))
  }
  const features=candidates.map(row=>zeros(row.length))
  const predict=zeros(n),err=zeros(n),force=zeros(n)
  function forecast(cut={}){
    // Commit the forecast before the new stimulus reaches the sensor.
    for(let i=0;i<n;i++){
      const row=candidates[i],u=features[i]
      for(let j=0;j<row.length;j++)u[j]=state.traces[row[j].lag][row[j].source]
      let y=0
      if(!cut.disconnect)for(const e of state.cells[i].active)y+=e.w*u[e.id]
      predict[i]=y
    }
    return predict.slice()
  }
  function sense(input,cut={}){
    const born=[],lost=[]
    for(let i=0;i<n;i++){
      const cell=state.cells[i],u=features[i]
      err[i]=input[i]-predict[i]
      force[i]=err[i]-mesh.restore*state.x[i]
      if(cut.freeze)continue
      const residual=arm==='stale'?cell.previous:arm==='zero'?0:err[i]
      cell.previous=err[i]
      let energy=g.floor
      for(const value of u)energy+=value*value
      const rate=g.rate*residual/energy
      let cursor=0
      const next=[]
      for(let j=0;j<u.length;j++){
        const edge=cell.active[cursor]?.id===j?cell.active[cursor++]:null
        const value=(1-g.leak)*(edge?edge.w:cell.credit[j])+rate*u[j]
        if(edge && (cut.lock||arm==='dense'||arm==='retain'||Math.abs(value)>=g.prune)){
          edge.age++
          edge.w=value
          next.push(edge)
        }else if(!cut.lock && !edge && Math.abs(value)>=g.grow){
          next.push({id:j,w:value,age:1})
          cell.credit[j]=0
          born.push([i,j])
        }else{
          if(edge)lost.push([i,j])
          cell.credit[j]=value
        }
      }
      cell.active=next
    }
    // Same lateral elasticity and damping as the parent Voice plane.
    for(const [a,b] of edges){
      const f=mesh.lateral*(state.x[b]-state.x[a])
      force[a]+=f;force[b]-=f
    }
    for(let i=0;i<n;i++){
      state.v[i]=mesh.damping*state.v[i]+force[i]
      state.x[i]+=state.v[i]
    }
    state.traces.pop()
    state.traces.unshift(input)
    return {input,prediction:predict.slice(),residual:err.slice(),motion:state.x.slice(),born,lost}
  }
  return {forecast,sense,trace:(site,lag=0)=>state.traces[lag][site],save:()=>structuredClone(state)}
}
