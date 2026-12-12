'use strict'
module.exports = () => {
  let ix=0, iy=0
  const clip=x=>Math.max(-1,Math.min(1,x))
  return ({cue,hunger,height,flow,dt})=>{
    const active=hunger && Math.hypot(...cue)>0
    const x=active?cue[0]:0, y=active?cue[1]:0
    ix=active?0:clip(ix-12*dt*flow[0])
    iy=active?0:clip(iy-12*dt*flow[1])
    return [clip(1.48*x-3*flow[0]+ix),clip(1.48*y-3*flow[1]+iy),clip(12*(.2-height))]
  }
}

