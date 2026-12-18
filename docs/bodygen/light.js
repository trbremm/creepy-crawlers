// Sample the frozen pupil only when the lamp moves. Normals are in screen space.
(function (D) {
  const tau = 2*Math.PI;
  const cool = ['#d3ffe1','#7cf2d5','#35cdc5','#249fc0','#386da9','#344981','#302e60','#1c193e'];
  const warm = ['#fff0ad','#ffd67b','#ffae5d','#ff8450','#ed5956','#c63b57','#923251','#592642'];
  D.lightField = function (pupil, degrees) {
    const sector = ((degrees%360+360)%360)/30;
    const j = Math.floor(sector), t = sector-j;
    const ring = Array.from({length:16}, (_,i) =>
      (1-t)*pupil.respond(i,j) + t*pupil.respond(i,(j+1)%12));
    return function shade(angle, bias=0, amber=false) {
      const u = (angle/tau*16%16+16)%16, k = Math.floor(u);
      const value = ring[k] + (u-k)*(ring[(k+1)%16]-ring[k]);
      return (amber ? warm : cool)[Math.max(0,Math.min(7,Math.round(value+bias)))];
    };
  };
})(DaVinci);
