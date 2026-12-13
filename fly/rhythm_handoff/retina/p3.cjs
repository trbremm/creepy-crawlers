'use strict';
const [past, now, bias] = [-185.04253573379708, 179.74149089230775, -3.222944962954031];
const mean = ring => ring.reduce((a,b)=>a+b,0)/ring.length;
module.exports = (previous, current) =>
  past*mean(previous) + now*mean(current) + bias > 0;
