'use strict';
const [past, now, bias] = [-184.923596789573, 180.24515265490328, -3.307927989013778];
const mean = ring => ring.reduce((a,b)=>a+b,0)/ring.length;
module.exports = (previous, current) =>
  past*mean(previous) + now*mean(current) + bias > 0;
