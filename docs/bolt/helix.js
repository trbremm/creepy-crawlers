// One axial sample delay, many interchangeable sleeves. Only the builder
// knows the pitch. The signal path gets scalar delays and rail IDs.
(function(root) {
  'use strict';
  const circle=n=>Array.from({length:n},(_,j)=>{
    const theta=2*Math.PI*j/n;
    return {x:Math.cos(theta),y:Math.sin(theta)};
  });
  const gap2=(a,b)=>(a.x-b.x)**2+(a.y-b.y)**2;

  // Sample an independent screw at unit axial spacing. Pitch is the
  // rise per revolution, in delay cells. An infinite pitch is straight.
  function sleeve(pitch,length) {
    return Array.from({length},(_,z)=>{
      const azimuth=2*Math.PI*z/pitch;
      return {x:Math.cos(azimuth),y:Math.sin(azimuth),z};
    });
  }
  const mirror=pins=>pins.map(p=>({...p,y:-p.y}));

  // Intersect each pin's axial slice with the surrounding straight rails.
  // Contact ends before the midpoint to avoid ambiguous double connections.
  function wire(rails,pins) {
    const reach2=gap2(rails[0],rails[1])*.25;
    const contacts=new Int16Array(pins.length).fill(-1);
    for (const pin of pins) {
      contacts[pin.z]=rails.findIndex(rail=>gap2(pin,rail)<reach2);
    }
    return contacts;
  }

  class Delay {
    constructor(length) {
      this.values=new Float64Array(length);
      this.head=0;
    }
    tick(value) {
      this.head=this.head===0?this.values.length-1:this.head-1;
      this.values[this.head]=value;
    }
    at(age) {
      return this.values[(this.head+age)%this.values.length];
    }
  }
  // Same readout for every sleeve. A rail sums signed pressure along
  // its length. The ring reports the first spatial moment of that load.
  class Pickup {
    constructor(rails,pins,scratch=new Float64Array(rails.length)) {
      this.rails=rails;
      this.contacts=wire(rails,pins);
      this.pressure=scratch;
    }
    read(delay) {
      const {contacts,pressure,rails}=this;
      pressure.fill(0);
      for (let age=0;age<contacts.length;age++) {
        const rail=contacts[age];
        if (rail>=0) pressure[rail]+=delay.at(age);
      }
      let x=0,y=0;
      for (let j=0;j<pressure.length;j++) {
        x+=pressure[j]*rails[j].x;
        y+=pressure[j]*rails[j].y;
      }
      return {i:x*2/contacts.length,q:y*2/contacts.length};
    }
  }
  function steering(shape='wound') {
    const rails=circle(5);
    let pins=sleeve(shape==='straight'?Infinity:5,5);
    if (shape==='mirror' || shape==='twice') pins=mirror(pins);
    if (shape==='twice') pins=mirror(pins);
    const delay=new Delay(pins.length), pickup=new Pickup(rails,pins);
    return {rails,pins,pickup,delay};
  }

  // Harmonic inclusion is a geometric test on the phase marks of one
  // common period. Every mark of a parent must touch a child mark.
  function nesting(limit) {
    const rings=Array.from({length:limit+1},(_,n)=>circle(n));
    const edges=[];
    for(let child=2;child<=limit;child++) {
      const rim=rings[child];
      for(let parent=1;parent<child;parent++) {
        const marks=rings[parent];
        if (marks.every(a=>rim.some(b=>gap2(a,b)<1e-16))) {
          edges.push({parent,child,share:marks.length/rim.length});
        }
      }
    }
    return edges;
  }
  const api={circle,sleeve,mirror,wire,Delay,Pickup,steering,nesting};
  if(typeof module!=='undefined') module.exports=api;
  else root.Helix=api;
})(globalThis);
