// Bounded measurement reference. Heading is supplied by the host.
export function createController(units=24) {
  let stopped=false, previous=0;
  return ({t,position,velocity})=>{
    const v=Math.hypot(...velocity), d=Math.hypot(...position);
    if(!Number.isFinite(t+v+d)||t<previous||t-previous>.25||
       (t<.5&&v>.01)||d>=.25||v>.22||t>=3.5) stopped=true;
    previous=t;
    return {speed:!stopped&&t>=.5?units/936:0,heading:0};
  };
}
