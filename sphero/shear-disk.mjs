// A disk cut out of a regular point lattice. At the receiving face of a
// unit-thickness sheet, affine shear translates each excited point by dx,dy.
// A local triangular kernel deposits it on the four neighboring sockets.
export class Disk {
  constructor(spacing=.006,radius=.18) {
    this.h=spacing; this.radius=radius;
    this.width=2*Math.ceil(radius/spacing)+3;
    this.mid=(this.width-1)/2;
  }
  deposit(field,x,y,mass){
    const u=x/this.h,v=y/this.h,i=Math.floor(u),j=Math.floor(v);
    for(const a of [i,i+1])for(const b of [j,j+1]){
      if((a*a+b*b)*this.h**2>this.radius**2)continue;
      const weight=(1-Math.abs(u-a))*(1-Math.abs(v-b))*mass;
      if(weight<=1e-14)continue;
      const key=(a+this.mid)*this.width+b+this.mid;
      field.set(key,(field.get(key)??0)+weight);
    }
  }
  position(key){
    return [(Math.floor(key/this.width)-this.mid)*this.h,(key%this.width-this.mid)*this.h];
  }
  patch(x,y){const field=new Map();this.deposit(field,x,y,1);return field;}
  transfer(field,dx,dy){
    const result=new Map();
    for(const [key,mass] of field){
      const [x,y]=this.position(key);
      this.deposit(result,x+dx,y+dy,mass);
    }
    return result;
  }
  read(field){
    let x=0,y=0,m=0,r2=0,center=0;
    for(const [key,w] of field){
      const [a,b]=this.position(key);
      x+=a*w;y+=b*w;m+=w;r2+=(a*a+b*b)*w;
      if(Math.hypot(a,b)<=.018)center+=w;
    }
    if(!m)throw Error('Patch left the disk');
    x/=m;y/=m;
    return {x,y,m,center,spread:Math.sqrt(Math.max(0,r2/m-x*x-y*y))};
  }
}
