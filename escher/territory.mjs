// Insert one hypothetical site at the artist's fork centre. Count
// pixels strictly closer to it than to any current ink pixel within
// the query disk. Sites beyond twice the radius cannot win a tie.
export function territory(ink,w,x,y,r=16,hit=null){
  const h=ink.length/w,sites=[];
  for(let b=-2*r;b<=2*r;b++)for(let a=-2*r;a<=2*r;a++){
    if(x+a>=0&&x+a<w&&y+b>=0&&y+b<h&&ink[(y+b)*w+x+a])sites.push([a,b]);
  }
  let area=0;
  for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++){
    const d=a*a+b*b;
    if(d>r*r||x+a<0||x+a>=w||y+b<0||y+b>=h)continue;
    if(!sites.some(([u,v])=>(u-a)**2+(v-b)**2<=d)){area++;if(hit)hit(a,b);}
  }
  return area;
}
