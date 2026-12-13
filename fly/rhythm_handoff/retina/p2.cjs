'use strict';
const [past, now, bias] = [-184.95205867609727, 179.40156503466486, -3.2097938927292766];
const mean = ring => ring.reduce((a,b)=>a+b,0)/ring.length;
module.exports = (previous, current) =>
  past*mean(previous) + now*mean(current) + bias > 0;
