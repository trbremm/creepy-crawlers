'use strict';
// Preserve each checkpoint's present weight and bias.
const mean = ring => ring.reduce((s,x)=>s+x,0)/ring.length;
const weights = [
  [180.24515265490328,-3.307927989013778],
  [179.40156503466486,-3.2097938927292766],
  [179.74149089230775,-3.222944962954031]
];
module.exports = seed => {
  const [w,b] = weights[seed-1];
  return (past,now)=>w*(mean(now)-mean(past))+b>0;
};
