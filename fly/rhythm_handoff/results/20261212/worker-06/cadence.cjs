'use strict';
module.exports = () => {
  let age=Infinity, last=0, run=0;
  return ({pulse,dt}) => {
    age+=dt;
    if(age>0.19) { last=0;run=0; }
    if(pulse) {
      const gap=age>=0.043 && age<=0.089 ? 1 : age>=0.107 && age<=0.165 ? 2 : 0;
      run=gap ? (last && last!==gap ? run+1 : 1) : 0;
      last=gap;
      age=0;
    }
    return Number(run>=3);
  };
};

