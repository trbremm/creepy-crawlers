import {develop} from '../volumes/escher.mjs';

export function run({board,saved,lessons=[],freeze=false,probes=[],frames=[],cut={}}) {
  const pupil=develop(board,saved);
  const responses=lessons.map(([pixels,label])=>pupil.practice(pixels,label,freeze));
  const tests=probes.map(pixels=>pupil.look(pixels,cut).action);
  const trace=probes.length ? pupil.look(probes[0],cut) : null;
  const drawings=frames.map(frame=>{
    if(frame.length!==28800)throw Error('wrong frame size');
    const actions=[];
    for(let y=1;y<120;y+=2)for(let x=1;x<240;x+=2) {
      const pixels=[];
      for(let j=y-2;j<=y+2;j++)for(let i=x-2;i<=x+2;i++)
        pixels.push(i<0||i>=240||j<0||j>=120 ? 0 : 1-frame[j*240+i]/255);
      actions.push(pupil.look(pixels,cut).action);
    }
    return actions;
  });
  return {state:pupil.save(),responses,tests,trace,drawings};
}
